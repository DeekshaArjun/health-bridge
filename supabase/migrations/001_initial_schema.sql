-- HealthBridge AI: Initial PostgreSQL Schema for Supabase (Mysuru MVP)
-- Postgres 17+ provides built-in gen_random_uuid().

-- Reusable trigger function to maintain updated_at timestamps
create or replace function public.set_updated_at()
returns trigger
language plpgsql
set search_path = ''
as $$
begin
  new.updated_at = now();
  return new;
end;
$$;

-- 1. providers (defined before users so users.provider_id can reference providers.id)
create table if not exists public.providers (
  id uuid primary key default gen_random_uuid(),
  slug text unique,
  name jsonb not null,
  description jsonb,
  categories text[] not null check (cardinality(categories) > 0),
  address text not null,
  district text not null default 'Mysuru',
  locality text,
  latitude double precision check (latitude is null or (latitude >= -90 and latitude <= 90)),
  longitude double precision check (longitude is null or (longitude >= -180 and longitude <= 180)),
  contact_method jsonb,
  availability_status text not null default 'unknown'
    check (availability_status in ('available', 'unavailable', 'unknown')),
  availability_updated_at timestamptz,
  verification_status text not null default 'pending'
    check (verification_status in ('verified', 'pending', 'rejected')),
  verification_note text,
  verification_source text,
  is_demo boolean not null default true,
  active boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint chk_demo_provider_not_verified check (not (is_demo = true and verification_status = 'verified'))
);

create index if not exists idx_providers_district_active_verif
  on public.providers (district, active, verification_status);
create index if not exists idx_providers_categories_gin
  on public.providers using gin (categories);
create index if not exists idx_providers_locality
  on public.providers (locality);

create trigger trg_providers_updated_at
  before update on public.providers
  for each row execute function public.set_updated_at();

-- 2. users (linked 1:1 to Supabase auth.users UUID)
create table if not exists public.users (
  id uuid primary key references auth.users(id) on delete cascade,
  display_name text not null,
  phone text,
  email text,
  role text not null default 'citizen'
    check (role in ('citizen', 'health_worker', 'provider', 'admin')),
  provider_id uuid references public.providers(id) on delete set null,
  preferred_language text not null default 'en'
    check (preferred_language in ('en', 'kn')),
  district text not null default 'Mysuru',
  locality text,
  status text not null default 'active'
    check (status in ('active', 'disabled')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint chk_provider_role_requires_provider_id check (role <> 'provider' or provider_id is not null)
);

create index if not exists idx_users_role on public.users (role);
create index if not exists idx_users_provider_id on public.users (provider_id);

create trigger trg_users_updated_at
  before update on public.users
  for each row execute function public.set_updated_at();

-- 3. schemes
create table if not exists public.schemes (
  id uuid primary key default gen_random_uuid(),
  slug text unique,
  name jsonb not null,
  department jsonb not null,
  category text not null,
  description jsonb not null,
  authoritative_criteria_text text not null,
  eligibility_rules jsonb not null default '[]'::jsonb,
  benefits jsonb default '[]'::jsonb,
  required_documents jsonb default '[]'::jsonb,
  application_steps jsonb default '[]'::jsonb,
  official_url text not null,
  source_title text not null,
  last_verified_at timestamptz not null default now(),
  verification_status text not null default 'needs_review'
    check (verification_status in ('verified', 'needs_review', 'inactive')),
  active boolean not null default true,
  coverage text not null check (coverage in ('district', 'state', 'national')),
  districts text[] not null default array['Mysuru']::text[],
  is_demo boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint chk_demo_scheme_not_verified check (not (is_demo = true and verification_status = 'verified'))
);

create index if not exists idx_schemes_category_verif_active
  on public.schemes (category, verification_status, active);
create index if not exists idx_schemes_districts_gin
  on public.schemes using gin (districts);

create trigger trg_schemes_updated_at
  before update on public.schemes
  for each row execute function public.set_updated_at();

-- 4. needs
create table if not exists public.needs (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.users(id) on delete cascade,
  category text not null,
  district text not null default 'Mysuru',
  locality text,
  answers jsonb not null default '{}'::jsonb,
  priority text,
  assigned_worker_ids uuid[] not null default array[]::uuid[],
  created_by uuid not null references public.users(id),
  status text not null default 'active' check (status in ('active', 'closed')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create index if not exists idx_needs_user_created
  on public.needs (user_id, created_at desc);
create index if not exists idx_needs_assigned_workers_gin
  on public.needs using gin (assigned_worker_ids);

create trigger trg_needs_updated_at
  before update on public.needs
  for each row execute function public.set_updated_at();

-- 5. consents
create table if not exists public.consents (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.users(id) on delete cascade,
  need_id uuid not null references public.needs(id) on delete cascade,
  provider_id uuid not null references public.providers(id) on delete restrict,
  purpose text not null,
  shared_fields text[] not null check (cardinality(shared_fields) > 0),
  status text not null default 'granted' check (status in ('granted', 'withdrawn')),
  granted_at timestamptz not null default now(),
  withdrawn_at timestamptz,
  recorded_by uuid not null references public.users(id)
);

create index if not exists idx_consents_user_granted
  on public.consents (user_id, granted_at desc);
create index if not exists idx_consents_need_provider
  on public.consents (need_id, provider_id);

-- 6. referrals
create table if not exists public.referrals (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.users(id) on delete cascade,
  need_id uuid not null references public.needs(id) on delete restrict,
  provider_id uuid not null references public.providers(id) on delete restrict,
  provider_name jsonb,
  provider_is_demo boolean not null default false,
  consent_id uuid not null references public.consents(id) on delete restrict,
  category text not null,
  district text not null default 'Mysuru',
  status text not null default 'SENT' check (
    status in (
      'SENT',
      'ACCEPTED',
      'DECLINED',
      'DELIVERED_PENDING_CONFIRMATION',
      'COMPLETED',
      'CANCELLED'
    )
  ),
  shared_fields text[] not null default array[]::text[],
  shared_summary jsonb not null default '{}'::jsonb,
  idempotency_key text not null,
  assigned_worker_ids uuid[] not null default array[]::uuid[],
  created_by uuid not null references public.users(id),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  accepted_at timestamptz,
  declined_at timestamptz,
  delivered_at timestamptz,
  completed_at timestamptz,
  unique (user_id, idempotency_key)
);

create index if not exists idx_referrals_user_created
  on public.referrals (user_id, created_at desc);
create index if not exists idx_referrals_provider_status_created
  on public.referrals (provider_id, status, created_at desc);
create index if not exists idx_referrals_assigned_workers_gin
  on public.referrals using gin (assigned_worker_ids);

create trigger trg_referrals_updated_at
  before update on public.referrals
  for each row execute function public.set_updated_at();

-- 7. referral_events (append-only status history)
create table if not exists public.referral_events (
  id uuid primary key default gen_random_uuid(),
  referral_id uuid not null references public.referrals(id) on delete cascade,
  actor_id uuid not null references public.users(id),
  actor_role text not null,
  event_type text not null,
  note text,
  created_at timestamptz not null default now()
);

create index if not exists idx_referral_events_referral_created
  on public.referral_events (referral_id, created_at asc);

-- 8. confirmations (dual delivery confirmation: max 1 per type per referral)
create table if not exists public.confirmations (
  id uuid primary key default gen_random_uuid(),
  referral_id uuid not null references public.referrals(id) on delete cascade,
  confirmed_by uuid not null references public.users(id),
  confirmation_type text not null
    check (confirmation_type in ('provider_delivery', 'recipient_received')),
  confirmed_at timestamptz not null default now(),
  unique (referral_id, confirmation_type)
);

create index if not exists idx_confirmations_referral
  on public.confirmations (referral_id);

-- 9. audit_logs
create table if not exists public.audit_logs (
  id uuid primary key default gen_random_uuid(),
  actor_id uuid not null references public.users(id),
  action text not null,
  resource_type text not null,
  resource_id text not null,
  request_id text,
  created_at timestamptz not null default now()
);

create index if not exists idx_audit_logs_created
  on public.audit_logs (created_at desc);
