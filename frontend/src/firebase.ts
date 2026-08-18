import { initializeApp } from 'firebase/app';
import { getAuth, GoogleAuthProvider, signInWithPopup, signOut as fbSignOut } from 'firebase/auth';
import { getFirestore } from 'firebase/firestore';

const firebaseConfig = {
  apiKey: import.meta.env.VITE_FIREBASE_API_KEY || "AIzaSy_DEFAULT_DEV_KEY",
  authDomain: import.meta.env.VITE_FIREBASE_AUTH_DOMAIN || "aifbar.firebaseapp.com",
  projectId: import.meta.env.VITE_FIREBASE_PROJECT_ID || "aifbar",
  storageBucket: import.meta.env.VITE_FIREBASE_STORAGE_BUCKET || "aifbar.appspot.com",
  messagingSenderId: import.meta.env.VITE_FIREBASE_MESSAGING_SENDER_ID || "102839710844050194152",
  appId: import.meta.env.VITE_FIREBASE_APP_ID || "1:102839710844050194152:web:aifbar"
};

const app = initializeApp(firebaseConfig);
export const auth = getAuth(app);
export const db = getFirestore(app);

export const googleProvider = new GoogleAuthProvider();

export const signInWithGoogle = async () => {
  try {
    const result = await signInWithPopup(auth, googleProvider);
    return result.user;
  } catch (error) {
    console.error("Error signing in with Google:", error);
    throw error;
  }
};

export const logout = async () => {
  try {
    await fbSignOut(auth);
  } catch (error) {
    console.error("Error signing out:", error);
  }
};
