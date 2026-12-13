import { createClient } from '@supabase/supabase-js';

const REQUIRED_ENV_FIELDS = [
  ['url', 'VITE_SUPABASE_URL'],
  ['anonKey', 'VITE_SUPABASE_ANON_KEY'],
];

let cachedClient = null;

function getSupabaseWebConfig() {
  const env = typeof import.meta !== 'undefined' && import.meta.env ? import.meta.env : {};
  return {
    url: (env.VITE_SUPABASE_URL || '').trim().replace(/\/+$/, ''),
    anonKey: (env.VITE_SUPABASE_ANON_KEY || '').trim(),
  };
}

function isPlaceholderValue(value) {
  const lowered = (value || '').toLowerCase();
  return !lowered || lowered.startsWith('your-') || lowered.startsWith('https://your-');
}

export function getSupabaseConfigStatus() {
  const cfg = getSupabaseWebConfig();
  const missingKeys = REQUIRED_ENV_FIELDS.filter(([field]) =>
    isPlaceholderValue(cfg[field])
  ).map(([, envName]) => envName);
  return {
    configured: missingKeys.length === 0,
    missingKeys,
  };
}

export function isSupabaseConfigured() {
  return getSupabaseConfigStatus().configured;
}

export function getSupabaseClient() {
  if (!isSupabaseConfigured()) {
    throw new Error('Supabase authentication is not configured yet.');
  }
  if (!cachedClient) {
    const { url, anonKey } = getSupabaseWebConfig();
    cachedClient = createClient(url, anonKey, {
      auth: {
        persistSession: true,
        autoRefreshToken: true,
      },
    });
  }
  return cachedClient;
}

export function subscribeAuthState(callback) {
  if (!isSupabaseConfigured()) {
    callback(null, 'INITIAL_SESSION');
    return () => {};
  }
  const supabase = getSupabaseClient();
  let lastNotifiedToken = undefined;

  const notifyOnce = (session, event) => {
    const tokenKey = session?.access_token || null;
    if (event === 'INITIAL_SESSION' && lastNotifiedToken !== undefined) {
      return;
    }
    if (tokenKey === lastNotifiedToken && event !== 'SIGNED_OUT') {
      return;
    }
    lastNotifiedToken = tokenKey;
    callback(session || null, event);
  };

  supabase.auth
    .getSession()
    .then(({ data }) => notifyOnce(data?.session || null, 'INITIAL_SESSION'))
    .catch(() => notifyOnce(null, 'INITIAL_SESSION'));

  const {
    data: { subscription },
  } = supabase.auth.onAuthStateChange((event, session) => {
    notifyOnce(session || null, event);
  });

  return () => subscription.unsubscribe();
}

export async function registerCitizen({
  email,
  password,
  displayName,
  locality = null,
  preferredLanguage = 'en',
}) {
  const supabase = getSupabaseClient();
  const { data, error } = await supabase.auth.signUp({
    email,
    password,
    options: {
      data: {
        display_name: displayName?.trim() || '',
        locality: locality || null,
        preferred_language: preferredLanguage === 'kn' ? 'kn' : 'en',
      },
    },
  });
  if (error) {
    throw new Error(error.message || 'Citizen registration failed.');
  }
  return {
    user: data?.user || null,
    session: data?.session || null,
    requiresEmailConfirmation: !data?.session,
  };
}

export async function loginWithEmail({ email, password }) {
  const supabase = getSupabaseClient();
  const { data, error } = await supabase.auth.signInWithPassword({
    email,
    password,
  });
  if (error) {
    throw new Error(error.message || 'Sign-in failed.');
  }
  return data.session;
}

export async function logoutUser() {
  if (!isSupabaseConfigured()) {
    return;
  }
  const supabase = getSupabaseClient();
  await supabase.auth.signOut();
}

export async function getCurrentAccessToken() {
  if (!isSupabaseConfigured()) {
    return null;
  }
  const supabase = getSupabaseClient();
  const { data } = await supabase.auth.getSession();
  return data?.session?.access_token || null;
}
