-- HealthBridge AI: Citizen benefit receipt and experience feedback for schemes and providers.

create table if not exists public.benefit_feedback (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.users(id) on delete cascade,
  target_type text not null check (target_type in ('scheme', 'provider')),
  target_id uuid not null,
  target_name text not null,
  outcome_status text not null check (outcome_status in ('received', 'applied_pending', 'facing_issue')),
  received_benefit boolean not null default false,
  rating integer check (rating is null or (rating >= 1 and rating <= 5)),
  comment text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create index if not exists idx_benefit_feedback_user_created
  on public.benefit_feedback (user_id, created_at desc);

create index if not exists idx_benefit_feedback_target
  on public.benefit_feedback (target_type, target_id, created_at desc);

alter table public.benefit_feedback enable row level security;

create policy "Benefit feedback read owner or admin"
  on public.benefit_feedback for select
  to authenticated
  using (
    user_id = (select auth.uid())
    or public.current_app_role() = 'admin'
  );

grant select, insert, update, delete on table public.benefit_feedback to service_role;
grant select on table public.benefit_feedback to authenticated;
