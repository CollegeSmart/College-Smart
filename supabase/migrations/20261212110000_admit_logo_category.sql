-- Uploaded university logos can be placed in one section (tab) of the logo strip.
alter table public.site_gallery add column if not exists category text check (category is null or category in ('usa','uk','asia','india','business','fashion'));
comment on column public.site_gallery.category is 'For the admits gallery: which university tab the logo belongs to (null = shown under All only).';
