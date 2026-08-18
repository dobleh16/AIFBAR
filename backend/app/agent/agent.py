"""
Agent orchestrator — runs the Claude tool-calling loop.

Flow:
  1. Build the message list from conversation history.
  2. Call Claude with all tool definitions.
  3. If Claude returns tool_use blocks, execute them deterministically.
  4. Feed tool results back to Claude (max N iterations).
  5. Return the final text response.
  6. On timeout or error → return the restaurant's fallback message.
"""
from __future__ import annotations

import asyncio
import json
import structlog
from typing import Any

import anthropic

from app.agent.prompts import get_system_prompt
from app.agent.schemas import (
    CalcularTotalInput,
    ConsultarEstadoPedidoInput,
    ConsultarMenuInput,
    CrearPedidoInput,
    EscalarAHumanoInput,
    VerificarZonaDomicilioInput,
)
from app.agent.tools import (
    delivery_tool,
    escalation_tool,
    menu_tool,
    order_tool,
    pricing_tool,
)
from app.config import get_settings
from app.db.firestore import get_db
from app.db.repositories.conversation_repo import ConversationRepository
from app.db.repositories.menu_repo import MenuRepository
from app.db.repositories.order_repo import OrderRepository
from app.db.repositories.restaurant_repo import RestaurantRepository
from app.models.conversation import Conversation

logger = structlog.get_logger(__name__)

# Collect all Claude tool definitions
ALL_TOOLS: list[dict[str, Any]] = [
    menu_tool.TOOL_DEFINITION,
    pricing_tool.TOOL_DEFINITION,
    order_tool.CREAR_PEDIDO_TOOL,
    order_tool.CONSULTAR_ESTADO_TOOL,
    delivery_tool.TOOL_DEFINITION,
    escalation_tool.TOOL_DEFINITION,
]


class AgentOrchestrator:
    def __init__(self) -> None:
        settings = get_settings()
        self._client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
        self._model = settings.claude_model
        self._max_iterations = settings.agent_max_iterations
        self._timeout = settings.agent_timeout_seconds

    async def run(
        self,
        conversation: Conversation,
        user_message: str,
        restaurant_fallback: str,
    ) -> str:
        """Execute the agent loop and return the final text response."""
        log = logger.bind(
            restaurant_id=conversation.restaurant_id,
            conversation_id=conversation.id,
        )
        try:
            return await asyncio.wait_for(
                self._run_loop(conversation, user_message, log),
                timeout=self._timeout,
            )
        except asyncio.TimeoutError:
            log.warning("agent_timeout")
            return restaurant_fallback
        except Exception as exc:
            log.error("agent_error", error=str(exc), exc_info=True)
            return restaurant_fallback

    async def _run_loop(
        self,
        conversation: Conversation,
        user_message: str,
        log: Any,
    ) -> str:
        # Build message history from persisted conversation
        history = self._build_history(conversation)
        history.append({"role": "user", "content": user_message})

        system_prompt = get_system_prompt(conversation.language)

        for iteration in range(self._max_iterations):
            log.info("agent_iteration", iteration=iteration)

            response = await self._client.messages.create(
                model=self._model,
                max_tokens=1024,
                system=system_prompt,
                tools=ALL_TOOLS,  # type: ignore[arg-type]
                messages=history,
            )

            log.info(
                "claude_response",
                stop_reason=response.stop_reason,
                content_types=[b.type for b in response.content],
            )

            # If Claude is done talking, return the text
            if response.stop_reason == "end_turn":
                text_blocks = [b for b in response.content if b.type == "text"]
                return text_blocks[0].text if text_blocks else ""

            # Process tool_use blocks
            if response.stop_reason == "tool_use":
                tool_results = []
                assistant_content = response.content

                for block in response.content:
                    if block.type != "tool_use":
                        continue

                    log.info("tool_call", tool=block.name, input=block.input)
                    result = await self._dispatch_tool(
                        tool_name=block.name,
                        tool_input=block.input,
                        conversation=conversation,
                        log=log,
                    )
                    log.info("tool_result", tool=block.name, result=result)

                    tool_results.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": json.dumps(result),
                        }
                    )

                # Append assistant turn + tool results to history
                history.append({"role": "assistant", "content": assistant_content})
                history.append({"role": "user", "content": tool_results})
                continue

            # Unexpected stop reason
            log.warning("unexpected_stop_reason", stop_reason=response.stop_reason)
            break

        # Max iterations reached — return last text content if any
        for msg in reversed(history):
            if msg["role"] == "assistant":
                content = msg["content"]
                if isinstance(content, list):
                    for block in content:
                        if hasattr(block, "type") and block.type == "text":
                            return block.text  # type: ignore[attr-defined]
        return ""

    async def _dispatch_tool(
        self,
        tool_name: str,
        tool_input: dict[str, Any],
        conversation: Conversation,
        log: Any,
    ) -> dict[str, Any]:
        """Route tool calls to their implementations and return serialised output."""
        db = get_db()
        menu_repo = MenuRepository(db)
        order_repo = OrderRepository(db)
        conversation_repo = ConversationRepository(db)
        restaurant_repo = RestaurantRepository(db)

        try:
            if tool_name == "consultar_menu":
                out = await menu_tool.consultar_menu(
                    ConsultarMenuInput(**tool_input),
                    menu_repo,
                    restaurant_repo,
                )
            elif tool_name == "calcular_total":
                out = pricing_tool.calcular_total(CalcularTotalInput(**tool_input))
            elif tool_name == "crear_pedido":
                out = await order_tool.crear_pedido(
                    CrearPedidoInput(**tool_input),
                    order_repo,
                )
            elif tool_name == "consultar_estado_pedido":
                out = await order_tool.consultar_estado_pedido(
                    ConsultarEstadoPedidoInput(**tool_input),
                    order_repo,
                )
            elif tool_name == "verificar_zona_domicilio":
                out = await delivery_tool.verificar_zona_domicilio(
                    VerificarZonaDomicilioInput(**tool_input),
                    db,
                )
            elif tool_name == "escalar_a_humano":
                out = await escalation_tool.escalar_a_humano(
                    EscalarAHumanoInput(**tool_input),
                    conversation_repo,
                )
            else:
                log.warning("unknown_tool", tool=tool_name)
                return {"error": f"Unknown tool: {tool_name}"}

            return out.model_dump(mode="json")

        except Exception as exc:
            log.error("tool_execution_error", tool=tool_name, error=str(exc))
            return {"error": str(exc)}

    @staticmethod
    def _build_history(conversation: Conversation) -> list[dict[str, Any]]:
        """Convert persisted messages to the Claude messages format."""
        history = []
        for msg in conversation.messages:
            if msg.role == "tool":
                # Tool results are embedded in user turns — skip here,
                # they're already in the stored history via the pair structure.
                continue
            history.append({"role": msg.role, "content": msg.content})
        return history
