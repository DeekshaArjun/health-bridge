/**
 * Resolve a bilingual { en, kn } field or plain string cleanly.
 */
export function pickLocalized(value, language = 'en') {
  if (!value) return '';
  if (typeof value === 'string') return value;
  if (typeof value === 'object') {
    return value[language] || value.en || value.kn || '';
  }
  return String(value);
}

export function formatVerificationDate(isoString) {
  if (!isoString) return 'N/A';
  const parsed = new Date(isoString);
  if (Number.isNaN(parsed.getTime())) return isoString;
  return parsed.toISOString().slice(0, 10);
}
