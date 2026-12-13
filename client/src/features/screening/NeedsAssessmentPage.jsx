import { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import PageHeader from '../../components/PageHeader';
import { useAuth } from '../../hooks/useAuth';
import { useLanguage } from '../../hooks/useLanguage';
import { createNeed, fetchCategories } from '../../lib/apiClient';
import { getCurrentAccessToken } from '../../lib/supabase';

export default function NeedsAssessmentPage() {
  const { role, profile } = useAuth();
  const { t, language } = useLanguage();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();

  const [step, setStep] = useState('form');
  const [guidedMode, setGuidedMode] = useState(false);
  const [questionIndex, setQuestionIndex] = useState(1); // 1..6 for SDOH check
  const [voiceStatus, setVoiceStatus] = useState(null);
  const [voiceTranscript, setVoiceTranscript] = useState('');
  const [localities, setLocalities] = useState([]);
  const [category, setCategory] = useState(
    searchParams.get('category') === 'medicine' ? 'medicine' : 'food'
  );
  const [locality, setLocality] = useState(profile?.locality || 'Saraswathipuram');
  const [citizenId, setCitizenId] = useState('');
  const [answers, setAnswers] = useState({
    ageGroup: '18_to_59',
    rationCardType: 'bpl_or_antyodaya',
    hasStateHealthCard: 'unsure',
    urgency: 'this_week',
    foodSupportType: 'dry_rations',
    householdSize: '2_to_4',
    medicineSupportType: 'generic_medicine_access',
    hasDoctorPrescription: 'yes',
  });
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchCategories()
      .then((res) => setLocalities(res.data?.localities || []))
      .catch(() => setLocalities([]));
  }, []);

  function updateAnswer(field, value) {
    setAnswers((prev) => ({ ...prev, [field]: value }));
  }

  function applyVoiceTranscript(spokenRaw) {
    const text = (spokenRaw || '').toLowerCase();
    setVoiceTranscript(spokenRaw);
    if (text.includes('medicine') || text.includes('hospital') || text.includes('ಔಷಧ') || text.includes('ಆಸ್ಪತ್ರೆ')) {
      setCategory('medicine');
    } else if (text.includes('food') || text.includes('meal') || text.includes('ration') || text.includes('ಆಹಾರ') || text.includes('ಪಡಿತರ')) {
      setCategory('food');
    }
    if (text.includes('urgent') || text.includes('today') || text.includes('immediate') || text.includes('ತುರ್ತು') || text.includes('ಇಂದು')) {
      updateAnswer('urgency', 'immediate');
    }
    if (text.includes('bpl') || text.includes('ಬಿಪಿಎಲ್')) {
      updateAnswer('rationCardType', 'bpl_or_antyodaya');
    }
    if (text.includes('yes') || text.includes('ಹೌದು')) {
      if (questionIndex === 4) updateAnswer('hasStateHealthCard', 'yes');
      if (questionIndex === 6 && category === 'medicine') updateAnswer('hasDoctorPrescription', 'yes');
    } else if (text.includes('no') || text.includes('ಇಲ್ಲ')) {
      if (questionIndex === 4) updateAnswer('hasStateHealthCard', 'no');
      if (questionIndex === 6 && category === 'medicine') updateAnswer('hasDoctorPrescription', 'no');
    }
    const matchedLocality = localities.find((loc) => text.includes(loc.toLowerCase()));
    if (matchedLocality) setLocality(matchedLocality);
  }

  function handleVoiceInput() {
    const Recognition =
      typeof window !== 'undefined' &&
      (window.SpeechRecognition || window.webkitSpeechRecognition);
    if (!Recognition) {
      setVoiceStatus('unsupported');
      return;
    }
    const recognition = new Recognition();
    recognition.lang = language === 'kn' ? 'kn-IN' : 'en-IN';
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;
    setVoiceStatus('listening');
    recognition.onresult = (event) => {
      const spoken = event.results?.[0]?.[0]?.transcript || '';
      applyVoiceTranscript(spoken);
      setVoiceStatus(null);
    };
    recognition.onerror = () => setVoiceStatus('unsupported');
    recognition.onend = () => setVoiceStatus((prev) => (prev === 'listening' ? null : prev));
    recognition.start();
  }

  function buildPayload() {
    const categoryAnswers =
      category === 'food'
        ? {
            foodSupportType: answers.foodSupportType,
            householdSize: answers.householdSize,
          }
        : {
            medicineSupportType: answers.medicineSupportType,
            hasDoctorPrescription: answers.hasDoctorPrescription,
          };

    const payload = {
      category,
      district: 'Mysuru',
      locality: locality || null,
      answers: {
        ageGroup: answers.ageGroup,
        rationCardType: answers.rationCardType,
        hasStateHealthCard: answers.hasStateHealthCard,
        urgency: answers.urgency,
        ...categoryAnswers,
      },
    };
    if (role === 'health_worker') {
      payload.citizenId = citizenId.trim();
    }
    return payload;
  }

  async function handleSubmit() {
    setSubmitting(true);
    setError(null);
    try {
      const token = await getCurrentAccessToken();
      const response = await createNeed(token, buildPayload());
      navigate(`/needs/${encodeURIComponent(response.data.id)}`);
    } catch (err) {
      setError(err.message || 'Unable to submit needs assessment.');
      setSubmitting(false);
    }
  }

  const payloadPreview = buildPayload();

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <PageHeader title={t.screening.title} subtitle={t.screening.subtitle} />

      <div className="flex flex-wrap items-center justify-between gap-3 rounded-md border border-primary/20 bg-surface p-3 text-sm">
        <span className="text-muted">{t.screening.privacyReminder}</span>
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => {
              setGuidedMode((prev) => !prev);
              setQuestionIndex(1);
            }}
            className="rounded border border-borderline bg-page px-2.5 py-1 text-xs font-semibold text-primary hover:border-primary"
          >
            {guidedMode ? t.screening.fullFormBtn : t.screening.guidedModeBtn}
          </button>
          <button
            type="button"
            onClick={handleVoiceInput}
            className="rounded bg-secondary px-2.5 py-1 text-xs font-semibold text-white hover:opacity-95"
          >
            {voiceStatus === 'listening' ? t.screening.voiceListening : t.screening.voiceBtn}
          </button>
        </div>
      </div>

      {voiceStatus === 'unsupported' && (
        <p className="rounded border border-warning/30 bg-warning/10 p-2.5 text-xs text-ink">
          {t.screening.voiceUnsupported}
        </p>
      )}
      {voiceTranscript && (
        <p className="rounded border border-success/30 bg-success/10 p-2.5 text-xs text-ink">
          {t.screening.voiceHeard} <span className="font-semibold">{voiceTranscript}</span>
        </p>
      )}

      {guidedMode && step === 'form' && (
        <div className="space-y-1.5 rounded-lg border border-borderline bg-surface p-4">
          <div className="flex items-center justify-between text-xs font-semibold text-ink">
            <span>
              {t.screening.questionProgress} {questionIndex} {t.screening.ofTotal}
            </span>
            <span className="text-primary">{Math.round((questionIndex / 6) * 100)}%</span>
          </div>
          <div className="h-2 w-full overflow-hidden rounded-full bg-page">
            <div
              className="h-full bg-primary transition-all"
              style={{ width: `${(questionIndex / 6) * 100}%` }}
            />
          </div>
        </div>
      )}

      {error && (
        <div role="alert" className="rounded-md border border-danger/30 bg-danger/10 p-3 text-sm text-danger">
          {error}
        </div>
      )}

      {step === 'form' ? (
        <form
          onSubmit={(e) => {
            e.preventDefault();
            setStep('review');
          }}
          className="space-y-4 rounded-lg border border-borderline bg-surface p-6"
        >
          {role === 'health_worker' && (
            <div>
              <label htmlFor="assess-citizen-id" className="block text-sm font-medium text-ink">
                {t.screening.citizenIdLabel}
              </label>
              <input
                id="assess-citizen-id"
                type="text"
                required
                value={citizenId}
                onChange={(e) => setCitizenId(e.target.value)}
                className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
              />
            </div>
          )}

          {(!guidedMode || questionIndex === 1) && (
          <div>
            <span className="block text-sm font-medium text-ink">{t.screening.categoryLabel}</span>
            <div className="mt-2 grid gap-3 sm:grid-cols-2">
              {['food', 'medicine'].map((cat) => (
                <label
                  key={cat}
                  className={`flex cursor-pointer items-center gap-2 rounded-md border p-3 text-sm font-medium ${
                    category === cat
                      ? 'border-primary bg-primary/5 text-primary'
                      : 'border-borderline bg-page text-ink'
                  }`}
                >
                  <input
                    type="radio"
                    name="category"
                    value={cat}
                    checked={category === cat}
                    onChange={() => setCategory(cat)}
                  />
                  <span>{cat === 'food' ? t.common.food : t.common.medicine}</span>
                </label>
              ))}
            </div>
          </div>
          )}

          <div className="grid gap-4 sm:grid-cols-2">
            {(!guidedMode || questionIndex === 1) && (
            <div>
              <label htmlFor="assess-locality" className="block text-sm font-medium text-ink">
                {t.screening.localityLabel}
              </label>
              <select
                id="assess-locality"
                value={locality}
                onChange={(e) => setLocality(e.target.value)}
                className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
              >
                <option value="">{t.providers.allLocalities}</option>
                {localities.map((loc) => (
                  <option key={loc} value={loc}>
                    {loc}
                  </option>
                ))}
              </select>
            </div>
            )}

            {(!guidedMode || questionIndex === 2) && (
            <div>
              <label htmlFor="assess-age" className="block text-sm font-medium text-ink">
                {t.screening.ageGroupLabel}
              </label>
              <select
                id="assess-age"
                value={answers.ageGroup}
                onChange={(e) => updateAnswer('ageGroup', e.target.value)}
                className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
              >
                {['under_18', '18_to_59', '60_plus'].map((opt) => (
                  <option key={opt} value={opt}>
                    {t.screening.options[opt]}
                  </option>
                ))}
              </select>
            </div>
            )}
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            {(!guidedMode || questionIndex === 3) && (
            <div>
              <label htmlFor="assess-ration" className="block text-sm font-medium text-ink">
                {t.screening.rationCardLabel}
              </label>
              <select
                id="assess-ration"
                value={answers.rationCardType}
                onChange={(e) => updateAnswer('rationCardType', e.target.value)}
                className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
              >
                {['bpl_or_antyodaya', 'apl', 'none', 'unsure'].map((opt) => (
                  <option key={opt} value={opt}>
                    {t.screening.options[opt]}
                  </option>
                ))}
              </select>
            </div>
            )}

            {(!guidedMode || questionIndex === 4) && (
            <div>
              <label htmlFor="assess-health-card" className="block text-sm font-medium text-ink">
                {t.screening.healthCardLabel}
              </label>
              <select
                id="assess-health-card"
                value={answers.hasStateHealthCard}
                onChange={(e) => updateAnswer('hasStateHealthCard', e.target.value)}
                className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
              >
                {['yes', 'no', 'unsure'].map((opt) => (
                  <option key={opt} value={opt}>
                    {t.screening.options[opt]}
                  </option>
                ))}
              </select>
            </div>
            )}
          </div>

          {(!guidedMode || questionIndex === 5) && (
          <div>
            <label htmlFor="assess-urgency" className="block text-sm font-medium text-ink">
              {t.screening.urgencyLabel}
            </label>
            <select
              id="assess-urgency"
              value={answers.urgency}
              onChange={(e) => updateAnswer('urgency', e.target.value)}
              className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
            >
              {['immediate', 'this_week', 'ongoing'].map((opt) => (
                <option key={opt} value={opt}>
                  {t.screening.options[opt]}
                </option>
              ))}
            </select>
          </div>
          )}

          {(!guidedMode || questionIndex === 6) && (category === 'food' ? (
            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label htmlFor="assess-food-type" className="block text-sm font-medium text-ink">
                  {t.screening.foodTypeLabel}
                </label>
                <select
                  id="assess-food-type"
                  value={answers.foodSupportType}
                  onChange={(e) => updateAnswer('foodSupportType', e.target.value)}
                  className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
                >
                  {['cooked_meals', 'dry_rations', 'both'].map((opt) => (
                    <option key={opt} value={opt}>
                      {t.screening.options[opt]}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label htmlFor="assess-household" className="block text-sm font-medium text-ink">
                  {t.screening.householdSizeLabel}
                </label>
                <select
                  id="assess-household"
                  value={answers.householdSize}
                  onChange={(e) => updateAnswer('householdSize', e.target.value)}
                  className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
                >
                  {['1', '2_to_4', '5_plus'].map((opt) => (
                    <option key={opt} value={opt}>
                      {t.screening.options[opt]}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          ) : (
            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label htmlFor="assess-med-type" className="block text-sm font-medium text-ink">
                  {t.screening.medicineTypeLabel}
                </label>
                <select
                  id="assess-med-type"
                  value={answers.medicineSupportType}
                  onChange={(e) => updateAnswer('medicineSupportType', e.target.value)}
                  className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
                >
                  {['cost_assistance', 'generic_medicine_access', 'clinic_navigation'].map(
                    (opt) => (
                      <option key={opt} value={opt}>
                        {t.screening.options[opt]}
                      </option>
                    )
                  )}
                </select>
              </div>
              <div>
                <label htmlFor="assess-rx" className="block text-sm font-medium text-ink">
                  {t.screening.prescriptionLabel}
                </label>
                <select
                  id="assess-rx"
                  value={answers.hasDoctorPrescription}
                  onChange={(e) => updateAnswer('hasDoctorPrescription', e.target.value)}
                  className="mt-1 w-full rounded-md border border-borderline bg-surface px-3 py-2 text-sm text-ink"
                >
                  {['yes', 'no', 'unsure'].map((opt) => (
                    <option key={opt} value={opt}>
                      {t.screening.options[opt]}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          ))}

          {guidedMode ? (
            <div className="flex flex-wrap justify-between gap-3 pt-2">
              <button
                type="button"
                disabled={questionIndex === 1}
                onClick={() => setQuestionIndex((q) => Math.max(1, q - 1))}
                className="rounded-md border border-borderline bg-page px-4 py-2 text-sm font-medium text-ink disabled:opacity-40"
              >
                {t.screening.prevStep}
              </button>
              {questionIndex < 6 ? (
                <button
                  type="button"
                  onClick={() => setQuestionIndex((q) => Math.min(6, q + 1))}
                  className="rounded-md bg-primary px-5 py-2 text-sm font-semibold text-white hover:bg-primary-dark"
                >
                  {t.screening.nextStep}
                </button>
              ) : (
                <button
                  type="submit"
                  className="rounded-md bg-primary px-5 py-2.5 text-sm font-semibold text-white hover:bg-primary-dark"
                >
                  {t.common.continue}
                </button>
              )}
            </div>
          ) : (
            <button
              type="submit"
              className="rounded-md bg-primary px-5 py-2.5 text-sm font-semibold text-white hover:bg-primary-dark"
            >
              {t.common.continue}
            </button>
          )}
        </form>
      ) : (
        <div className="space-y-4 rounded-lg border border-borderline bg-surface p-6">
          <h2 className="text-lg font-semibold text-ink">{t.screening.reviewTitle}</h2>

          <dl className="grid gap-3 rounded border border-borderline bg-page p-4 text-sm sm:grid-cols-2">
            <div>
              <dt className="font-semibold text-ink">{t.screening.categoryLabel}</dt>
              <dd className="text-muted">
                {payloadPreview.category === 'food' ? t.common.food : t.common.medicine}
              </dd>
            </div>
            <div>
              <dt className="font-semibold text-ink">{t.screening.localityLabel}</dt>
              <dd className="text-muted">{payloadPreview.locality || 'Mysuru'}</dd>
            </div>
            {Object.entries(payloadPreview.answers).map(([key, val]) => (
              <div key={key}>
                <dt className="font-semibold text-ink">{key}</dt>
                <dd className="text-muted">{t.screening.options[val] || String(val)}</dd>
              </div>
            ))}
          </dl>

          <div className="flex flex-wrap gap-3">
            <button
              type="button"
              onClick={() => setStep('form')}
              disabled={submitting}
              className="rounded-md border border-borderline bg-page px-4 py-2 text-sm font-medium text-ink"
            >
              {t.screening.editAnswers}
            </button>
            <button
              type="button"
              onClick={handleSubmit}
              disabled={submitting}
              className="rounded-md bg-primary px-5 py-2 text-sm font-semibold text-white hover:bg-primary-dark disabled:opacity-60"
            >
              {submitting ? t.screening.submitting : t.screening.submitAssessment}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
