export interface NavLink {
  label: string;
  href: string;
}

/**
 * In-page anchors only, for now — there are no other real pages to link to
 * yet (see docs/00-spec.md roadmap). Adding a link here that points at a
 * route with no matching page in app/ is a broken promise to the user;
 * don't add one without building the page first.
 */
export const NAV_LINKS: NavLink[] = [
  { label: "Catalog", href: "/catalog" },
  { label: "How it works", href: "/#how-it-works" },
  { label: "Features", href: "/#features" },
];
