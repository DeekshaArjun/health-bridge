import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react';
import {
  getCurrentAccessToken,
  isSupabaseConfigured,
  loginWithEmail,
  logoutUser,
  subscribeAuthState,
} from '../lib/supabase';
import { fetchMe, registerCitizenAccount, updateMe } from '../lib/apiClient';
import { useLanguage } from './useLanguage';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const { setLanguage } = useLanguage();
  const [session, setSession] = useState(null);
  const [profile, setProfile] = useState(null);
  const [authLoading, setAuthLoading] = useState(true);
  const [authError, setAuthError] = useState(null);
  const loadedUserIdRef = useRef(null);
  const profileRef = useRef(null);

  const loadBackendProfile = useCallback(
    async (activeSession) => {
      if (!activeSession?.access_token) {
        loadedUserIdRef.current = null;
        profileRef.current = null;
        setProfile(null);
        setAuthError(null);
        return null;
      }
      const response = await fetchMe(activeSession.access_token);
      const userProfile = response.data;
      loadedUserIdRef.current = activeSession?.user?.id || userProfile?.uid || null;
      profileRef.current = userProfile;
      setProfile(userProfile);
      setAuthError(null);
      if (userProfile?.preferredLanguage === 'en' || userProfile?.preferredLanguage === 'kn') {
        setLanguage(userProfile.preferredLanguage);
      }
      return userProfile;
    },
    [setLanguage]
  );

  useEffect(() => {
    const unsubscribe = subscribeAuthState(async (nextSession) => {
      setSession(nextSession);
      if (!nextSession) {
        loadedUserIdRef.current = null;
        profileRef.current = null;
        setProfile(null);
        setAuthLoading(false);
        return;
      }
      const nextUid = nextSession?.user?.id || null;
      if (nextUid && nextUid === loadedUserIdRef.current && profileRef.current) {
        // Token refresh or tab focus for the already-verified user: keep active UI untouched
        setAuthLoading(false);
        return;
      }
      try {
        await loadBackendProfile(nextSession);
      } catch (err) {
        setAuthError(err.message || 'Unable to verify session with server.');
      } finally {
        setAuthLoading(false);
      }
    });
    return unsubscribe;
  }, [loadBackendProfile]);

  const register = useCallback(
    async ({
      email,
      password,
      displayName,
      locality,
      preferredLanguage,
      accountType = 'citizen',
    }) => {
      setAuthError(null);
      const payload = {
        email,
        password,
        displayName,
        locality: locality || null,
        preferredLanguage: preferredLanguage === 'kn' ? 'kn' : 'en',
        accountType: accountType === 'admin' ? 'admin' : 'citizen',
      };
      await registerCitizenAccount(payload);
      return {
        registered: true,
        requiresEmailConfirmation: false,
      };
    },
    []
  );

  const login = useCallback(
    async ({ email, password }) => {
      setAuthError(null);
      const nextSession = await loginWithEmail({ email, password });
      setSession(nextSession);
      const userProfile = await loadBackendProfile(nextSession);
      return { session: nextSession, profile: userProfile };
    },
    [loadBackendProfile]
  );

  const logout = useCallback(async () => {
    await logoutUser();
    loadedUserIdRef.current = null;
    profileRef.current = null;
    setSession(null);
    setProfile(null);
    setAuthError(null);
  }, []);

  const saveProfile = useCallback(
    async (updates) => {
      const token = await getCurrentAccessToken();
      if (!token) {
        throw new Error('Authentication is required.');
      }
      const response = await updateMe(token, updates);
      setProfile(response.data);
      if (response.data?.preferredLanguage === 'kn' || response.data?.preferredLanguage === 'en') {
        setLanguage(response.data.preferredLanguage);
      }
      return response.data;
    },
    [setLanguage]
  );

  const value = {
    user: session?.user || null,
    session,
    profile,
    role: profile?.role || null,
    isAuthenticated: Boolean(session?.user && profile),
    isConfigured: isSupabaseConfigured(),
    authLoading,
    authError,
    register,
    login,
    logout,
    saveProfile,
    refreshProfile: () => loadBackendProfile(session),
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}

export function getHomeRouteForRole(role) {
  switch (role) {
    case 'provider':
      return '/provider';
    case 'health_worker':
      return '/worker';
    case 'admin':
      return '/admin';
    default:
      return '/dashboard';
  }
}
