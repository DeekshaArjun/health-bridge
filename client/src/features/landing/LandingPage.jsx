import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuth, getHomeRouteForRole } from '../../hooks/useAuth';
import { useLanguage } from '../../hooks/useLanguage';
import { fetchCategories } from '../../lib/apiClient';
import { pickLocalized } from '../../lib/localize';

export default function LandingPage() {
  const { t, language } = useLanguage();
  const { isAuthenticated, role } = useAuth();
  const [categories, setCategories] = useState([]);

  useEffect(() => {
    fetchCategories()
      .then((res) => setCategories(res.data?.categories || []))
      .catch(() => setCategories([]));
  }, []);

  const activeCategories = categories.filter((c) => c.enabledForMvp);
  const futureCategories = categories.filter((c) => !c.enabledForMvp);

  return (
    <div className="space-y-6">
      <section className="rounded-lg border border-borderline bg-surface p-6 shadow-sm">
        <p className="mb-2 inline-block rounded border border-borderline bg-page px-2.5 py-1 text-xs font-semibold text-primary">
          {t.regionBadge}
        </p>
        <h1 className="text-2xl font-bold text-ink sm:text-3xl">
          {t.landing.title}
        </h1>
        <p className="mt-3 max-w-2xl text-base text-muted">
          {t.landing.subtitle}
        </p>

        <div className="mt-6 flex flex-wrap gap-3">
          <Link
            to="/schemes"
            className="rounded-md bg-primary px-4 py-2.5 text-sm font-semibold text-white hover:bg-primary-dark"
          >
            {t.landing.browseSchemesCta}
          </Link>
          <Link
            to="/providers"
            className="rounded-md border border-primary bg-surface px-4 py-2.5 text-sm font-semibold text-primary hover:bg-page"
          >
            {t.landing.browseProvidersCta}
          </Link>
          {isAuthenticated ? (
            <Link
              to={getHomeRouteForRole(role)}
              className="rounded-md bg-secondary px-4 py-2.5 text-sm font-semibold text-white hover:opacity-95"
            >
              {t.landing.dashboardCta}
            </Link>
          ) : (
            <Link
              to="/register"
              className="rounded-md border border-borderline bg-page px-4 py-2.5 text-sm font-semibold text-ink hover:bg-borderline/40"
            >
              {t.landing.citizenRegisterCta}
            </Link>
          )}
        </div>
      </section>

      <section aria-labelledby="pillars-heading" className="space-y-3">
        <h2 id="pillars-heading" className="text-lg font-semibold text-ink">
          {t.landing.pillarsTitle}
        </h2>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[
            {
              key: 'foodCenter',
              title: t.common.foodCenter,
              desc: t.landing.foodCenterDesc,
              to: '/providers?serviceType=food_center',
            },
            {
              key: 'medicineService',
              title: t.common.medicineService,
              desc: t.landing.medicineServiceDesc,
              to: '/providers?serviceType=medicine_service',
            },
            {
              key: 'governmentWelfare',
              title: t.common.governmentWelfare,
              desc: t.landing.governmentWelfareDesc,
              to: '/schemes?schemeType=government_welfare',
            },
            {
              key: 'communityOrg',
              title: t.common.communityOrg,
              desc: t.landing.communityOrgDesc,
              to: '/providers?serviceType=community_org',
            },
          ].map((pillar) => (
            <Link
              key={pillar.key}
              to={pillar.to}
              className="flex flex-col justify-between rounded-lg border border-borderline bg-surface p-4 shadow-sm transition hover:border-primary"
            >
              <div>
                <h3 className="text-base font-semibold text-primary">{pillar.title}</h3>
                <p className="mt-1.5 text-xs text-muted">{pillar.desc}</p>
              </div>
              <span className="mt-3 text-xs font-semibold text-primary">
                {t.landing.exploreSectionCta} →
              </span>
            </Link>
          ))}
        </div>
      </section>

      <section aria-labelledby="categories-heading" className="space-y-3">
        <h2 id="categories-heading" className="text-lg font-semibold text-ink">
          {t.landing.categoriesTitle}
        </h2>
        <div className="grid gap-4 sm:grid-cols-2">
          {(activeCategories.length > 0
            ? activeCategories
            : [
                {
                  id: 'food',
                  labels: { en: t.common.food, kn: t.common.food },
                  description: { en: t.dashboard.foodDesc, kn: t.dashboard.foodDesc },
                },
                {
                  id: 'medicine',
                  labels: { en: t.common.medicine, kn: t.common.medicine },
                  description: { en: t.dashboard.medicineDesc, kn: t.dashboard.medicineDesc },
                },
              ]
          ).map((cat) => (
            <div
              key={cat.id}
              className="rounded-lg border border-borderline bg-surface p-5"
            >
              <h3 className="text-base font-semibold text-primary">
                {pickLocalized(cat.labels, language)}
              </h3>
              <p className="mt-1 text-sm text-muted">
                {pickLocalized(cat.description, language)}
              </p>
              <div className="mt-3 flex flex-wrap gap-3 text-sm font-medium">
                <Link
                  to={`/schemes?category=${encodeURIComponent(cat.id)}`}
                  className="text-primary underline hover:text-primary-dark"
                >
                  {t.landing.browseSchemesCta}
                </Link>
                <Link
                  to={`/providers?category=${encodeURIComponent(cat.id)}`}
                  className="text-secondary underline"
                >
                  {t.landing.browseProvidersCta}
                </Link>
              </div>
            </div>
          ))}
        </div>

        <p className="text-xs text-muted">
          <span className="font-semibold">{t.common.futureCategoriesLabel}:</span>{' '}
          {futureCategories.length > 0
            ? futureCategories.map((c) => pickLocalized(c.labels, language)).join(', ')
            : t.common.futureCategoriesList}
        </p>
      </section>

      <section
        aria-labelledby="disclaimer-heading"
        className="rounded-lg border border-borderline bg-surface p-5"
      >
        <h2 id="disclaimer-heading" className="text-lg font-semibold text-ink">
          {t.landing.disclaimerTitle}
        </h2>
        <p className="mt-2 text-sm text-muted">{t.landing.disclaimerBody}</p>
      </section>
    </div>
  );
}
