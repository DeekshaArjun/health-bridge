import { createContext, useContext, useEffect, useState } from 'react';
import en from '../locales/en';
import kn from '../locales/kn';

const LOCALES = { en, kn };
const STORAGE_KEY = 'healthbridge_lang';

const LanguageContext = createContext(null);

export function LanguageProvider({ children, initialLanguage }) {
  const [language, setLanguage] = useState(() => {
    if (initialLanguage === 'kn' || initialLanguage === 'en') {
      return initialLanguage;
    }
    try {
      const saved = window.localStorage.getItem(STORAGE_KEY);
      return saved === 'kn' ? 'kn' : 'en';
    } catch {
      return 'en';
    }
  });

  useEffect(() => {
    document.documentElement.lang = language;
    try {
      window.localStorage.setItem(STORAGE_KEY, language);
    } catch {
      // Ignore storage errors in restricted browsing contexts
    }
  }, [language]);

  const t = LOCALES[language] || en;

  return (
    <LanguageContext.Provider value={{ language, setLanguage, t }}>
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  const context = useContext(LanguageContext);
  if (!context) {
    throw new Error('useLanguage must be used within a LanguageProvider');
  }
  return context;
}
