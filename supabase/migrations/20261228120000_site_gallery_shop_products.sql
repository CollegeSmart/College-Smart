-- Allow a photo gallery per merchandise product (gallery name "shop-<product-slug>").
alter table public.site_gallery drop constraint if exists site_gallery_gallery_check;
alter table public.site_gallery add constraint site_gallery_gallery_check check (
  gallery = any (array['spoken-at','campus','past-sessions','admits','home-moments','testimonials','testimonials-career','instagram'])
  or gallery ~ '^shop-[a-z0-9-]{1,60}$'
);
