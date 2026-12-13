-- HealthBridge AI: Explicit schema and table privileges for PostgREST / Data API access.
-- Necessary when newly created tables do not inherit default Data API role grants.
-- All mutations remain restricted to the server-side Flask backend (service_role).

grant usage on schema public to service_role, anon, authenticated;

-- Backend service_role requires full CRUD on application tables & sequences
grant select, insert, update, delete on all tables in schema public to service_role;
grant usage, select on all sequences in schema public to service_role;

-- Direct Supabase client access stays read-only and strictly governed by 002_rls_policies.sql
grant select on table public.schemes, public.providers to anon, authenticated;
grant select on table
  public.users,
  public.needs,
  public.consents,
  public.referrals,
  public.referral_events,
  public.confirmations,
  public.audit_logs
to authenticated;

-- Ensure future tables created in migrations remain accessible to backend service_role
alter default privileges in schema public
  grant select, insert, update, delete on tables to service_role;
alter default privileges in schema public
  grant usage, select on sequences to service_role;
