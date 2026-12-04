## UI Pro Max Stack Guidelines
**Stack:** html-tailwind | **Query:** responsive layout semantic
**Source:** stacks/html-tailwind.csv | **Found:** 4 results

### Result 1
- **Category:** Colors
- **Guideline:** Semantic colors
- **Description:** Define semantic design tokens with CSS-first @theme
- **Do:** Declare --color-primary and related tokens in @theme
- **Don't:** Repeat palette utilities in components
- **Code Good:** bg-primary
- **Code Bad:** bg-blue-500 everywhere
- **Severity:** Medium
- **Docs URL:** https://tailwindcss.com/docs/theme
- **Applies To:** html-tailwind 4.3
- **Status:** active
- **Verified At:** 2026-08-13

### Result 2
- **Category:** Layout
- **Guideline:** Responsive padding
- **Description:** Adjust padding for different screen sizes
- **Do:** px-4 md:px-6 lg:px-8
- **Don't:** Same padding all sizes
- **Code Good:** px-4 sm:px-6 lg:px-8
- **Code Bad:** px-8 (same all sizes)
- **Severity:** Medium
- **Docs URL:** 
- **Applies To:** html-tailwind 4.3
- **Status:** active
- **Verified At:** 2026-08-13

### Result 3
- **Category:** Images
- **Guideline:** Responsive image layout
- **Description:** Adjust image sizing and placement mobile-first with breakpoint variants
- **Do:** w-full md:w-1/2
- **Don't:** Use a fixed desktop width at every viewport
- **Code Good:** w-full md:max-w-xl
- **Code Bad:** w-[900px]
- **Severity:** High
- **Docs URL:** https://tailwindcss.com/docs/responsive-design
- **Applies To:** html-tailwind 4.3
- **Status:** active
- **Verified At:** 2026-08-13

### Result 4
- **Category:** Colors
- **Guideline:** Theme color variables
- **Description:** Declare color namespaces in @theme so Tailwind generates semantic utilities
- **Do:** @theme { --color-primary: oklch(...); }
- **Don't:** Use arbitrary CSS-variable utilities for registered tokens
- **Code Good:** bg-primary
- **Code Bad:** bg-[var(--color-primary)]
- **Severity:** Medium
- **Docs URL:** https://tailwindcss.com/docs/colors#customizing-your-colors
- **Applies To:** html-tailwind 4.3
- **Status:** active
- **Verified At:** 2026-08-13

