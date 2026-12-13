import { useEffect, useRef, useState } from 'react';
import { useLanguage } from '../hooks/useLanguage';
import { pickLocalized } from '../lib/localize';

const MYSURU_CENTER = [12.3051, 76.6551];

/**
 * Client-side Leaflet + OpenStreetMap view of Mysuru providers.
 * Providers without reliable coordinates are excluded from map pins and kept in the list view.
 */
export default function ProviderMap({ providers = [], onSelectProvider, heightClass = 'h-80' }) {
  const { language, t } = useLanguage();
  const containerRef = useRef(null);
  const mapRef = useRef(null);
  const [tileWarning, setTileWarning] = useState(false);

  const mappableProviders = providers.filter(
    (p) => typeof p.latitude === 'number' && typeof p.longitude === 'number'
  );

  useEffect(() => {
    if (typeof window === 'undefined' || !containerRef.current) {
      return undefined;
    }

    let cancelled = false;
    let mapInstance = null;

    async function initMap() {
      const L = (await import('leaflet')).default;
      await import('leaflet/dist/leaflet.css');

      if (cancelled || !containerRef.current) return;

      if (mapRef.current) {
        mapRef.current.remove();
        mapRef.current = null;
      }

      mapInstance = L.map(containerRef.current, {
        center: MYSURU_CENTER,
        zoom: 12,
      });
      mapRef.current = mapInstance;

      const tiles = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; OpenStreetMap contributors',
        maxZoom: 18,
      });
      tiles.on('tileerror', () => setTileWarning(true));
      tiles.addTo(mapInstance);

      const bounds = [];
      mappableProviders.forEach((provider) => {
        const coords = [provider.latitude, provider.longitude];
        bounds.push(coords);

        const isVerified =
          provider.verificationStatus === 'verified' && provider.isDemo === false;
        const markerColor = isVerified ? '#237A4B' : '#9A5B00';

        const marker = L.circleMarker(coords, {
          radius: 9,
          color: '#17212B',
          weight: 1.5,
          fillColor: markerColor,
          fillOpacity: 0.9,
        }).addTo(mapInstance);

        const name = pickLocalized(provider.name, language);
        const badgeLabel = isVerified
          ? t.badges.providerVerified
          : provider.isDemo
          ? t.badges.providerDemo
          : t.badges.providerPending;

        const popupEl = document.createElement('div');
        const titleEl = document.createElement('strong');
        titleEl.textContent = name;
        const badgeEl = document.createElement('div');
        badgeEl.textContent = badgeLabel;
        badgeEl.style.fontSize = '12px';
        badgeEl.style.marginTop = '2px';
        const locEl = document.createElement('div');
        const distText =
          provider.distanceIsApproximate && provider.distanceKm !== null
            ? ` · ${t.providers.approxDistance}: ~${provider.distanceKm} km`
            : '';
        locEl.textContent = `${provider.locality || provider.district}${distText}`;
        locEl.style.fontSize = '12px';
        popupEl.append(titleEl, badgeEl, locEl);

        if (onSelectProvider) {
          const btn = document.createElement('button');
          btn.type = 'button';
          btn.textContent = t.providers.viewDetails;
          btn.style.marginTop = '6px';
          btn.style.color = '#174A72';
          btn.style.fontWeight = '600';
          btn.style.textDecoration = 'underline';
          btn.onclick = () => onSelectProvider(provider.id);
          popupEl.append(btn);
        }

        marker.bindPopup(popupEl);
      });

      if (bounds.length > 1) {
        mapInstance.fitBounds(bounds, { padding: [30, 30] });
      } else if (bounds.length === 1) {
        mapInstance.setView(bounds[0], 14);
      }
    }

    initMap().catch(() => setTileWarning(true));

    return () => {
      cancelled = true;
      if (mapRef.current) {
        mapRef.current.remove();
        mapRef.current = null;
      }
    };
  }, [mappableProviders.map((p) => p.id).join(','), language]);

  return (
    <div className="space-y-2">
      {tileWarning && (
        <p className="rounded border border-warning/30 bg-warning/10 p-2 text-xs text-ink">
          {t.providers.mapTileFallback}
        </p>
      )}
      {mappableProviders.length === 0 ? (
        <div className="rounded-lg border border-borderline bg-surface p-6 text-center text-sm text-muted">
          {t.providers.noMappedProviders}
        </div>
      ) : (
        <div
          ref={containerRef}
          aria-label="Mysuru providers map"
          className={`${heightClass} w-full rounded-lg border border-borderline bg-page`}
        />
      )}
      <p className="text-xs text-muted">
        {mappableProviders.length} / {providers.length} {t.providers.mappedCountNote}
      </p>
    </div>
  );
}
