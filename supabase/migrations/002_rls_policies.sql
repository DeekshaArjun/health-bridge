-- HealthBridge AI: Row Level Security (RLS) Policies for Supabase PostgreSQL
-- All business operations go through the Flask backend (service-role key, strictly server-side).
-- Direct anon/authenticated PostgREST access to private tables is locked down via RLS.

alter table public.users enable row level security;
alter table public.needs enable row level security;
alter table public.schemes enable row level security;
alter table public.providers enable row level security;
alter table public.consents enable row level security;
alter table public.referrals enable row level security;
alter table public.referral_events enable row level security;
alter table public.confirmations enable row level security;
alter table public.audit_logs enable row level security;

-- Helper functions using SECURITY INVOKER (respecting users RLS) and fixed search_path
create or replace function public.current_app_role()
returns text
language sql
stable
security invoker
set search_path = ''
as $$
  select role from public.users where id = (select auth.uid());
$$;

create or replace function public.current_provider_id()
returns uuid
language sql
stable
security invoker
set search_path = ''
as $$
  select provider_id from public.users where id = (select auth.uid());
$$;

-- Public catalogue read policies (only active, non-rejected/non-inactive records)
create policy "Public read active schemes"
  on public.schemes for select
  to anon, authenticated
  using (active = true and verification_status <> 'inactive');

create policy "Public read active providers"
  on public.providers for select
  to anon, authenticated
  using (active = true and verification_status <> 'rejected');

-- Users: authenticated users may read only their own profile; writes happen via Flask
create policy "Users read own profile"
  on public.users for select
  to authenticated
  using (id = (select auth.uid()));

-- Needs: citizen owner, assigned health worker, or admin read-only
create policy "Needs read owner or assigned worker"
  on public.needs for select
  to authenticated
  using (
    user_id = (select auth.uid())
    or (select auth.uid()) = any(assigned_worker_ids)
    or public.current_app_role() = 'admin'
  );

-- Consents: citizen owner only
create policy "Consents read owner"
  on public.consents for select
  to authenticated
  using (user_id = (select auth.uid()));

-- Referrals: citizen owner, assigned provider organization, assigned worker, or admin
create policy "Referrals read authorized parties"
  on public.referrals for select
  to authenticated
  using (
    user_id = (select auth.uid())
    or (
      public.current_app_role() = 'provider'
      and provider_id = public.current_provider_id()
    )
    or (select auth.uid()) = any(assigned_worker_ids)
    or public.current_app_role() = 'admin'
  );

-- Referral events & confirmations: readable only if parent referral is visible
create policy "Referral events read authorized"
  on public.referral_events for select
  to authenticated
  using (
    exists (
      select 1 from public.referrals r
      where r.id = referral_id
        and (
          r.user_id = (select auth.uid())
          or (public.current_app_role() = 'provider' and r.provider_id = public.current_provider_id())
          or (select auth.uid()) = any(r.assigned_worker_ids)
          or public.current_app_role() = 'admin'
        )
    )
  );

create policy "Confirmations read authorized"
  on public.confirmations for select
  to authenticated
  using (
    exists (
      select 1 from public.referrals r
      where r.id = referral_id
        and (
          r.user_id = (select auth.uid())
          or (public.current_app_role() = 'provider' and r.provider_id = public.current_provider_id())
          or (select auth.uid()) = any(r.assigned_worker_ids)
          or public.current_app_role() = 'admin'
        )
    )
  );

-- Audit logs: admin read only; no direct client writes to any protected table
create policy "Audit logs read admin only"
  on public.audit_logs for select
  to authenticated
  using (public.current_app_role() = 'admin');
