-- Allow uploaded university logos to be placed in the new Dubai tab.
alter table public.site_gallery drop constraint if exists site_gallery_category_check;
alter table public.site_gallery add constraint site_gallery_category_check check (category is null or category in ('usa','uk','asia','dubai','india','business','fashion'));
