create extension if not exists pg_net;
alter table public.leads add column if not exists notified_at timestamptz;
update public.leads set notified_at = coalesce(created_at, now()) where notified_at is null;
create or replace function public.notify_new_lead() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  perform net.http_post(
    url := 'https://hfkedgzvzrpxyomhsiii.supabase.co/functions/v1/notify-lead',
    body := jsonb_build_object('id', new.id),
    headers := '{"Content-Type":"application/json"}'::jsonb,
    timeout_milliseconds := 5000);
  return new;
exception when others then
  return new; -- never block saving a lead
end $$;
revoke execute on function public.notify_new_lead() from public, anon, authenticated;
drop trigger if exists leads_notify on public.leads;
create trigger leads_notify after insert on public.leads
  for each row execute function public.notify_new_lead();
