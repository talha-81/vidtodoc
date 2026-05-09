# Issue #23: Fix Theme Inconsistencies & styling Artifacts

**Status**: Closed
**Priority**: High
**Labels**: `bug`, `frontend`, `ui/ux`, `theme`

## Description

Users reported significant visual inconsistencies when switching between Light and Dark modes. Specifically, the **Home**, **Login**, and **Register** pages retained dark mode elements (backgrounds, text) even when the application was in Light Mode. Additionally, the `Input` fields on authentication pages displayed "double border" artifacts and unexpected background blocks.

## Problems Identified

1. **Home Page Forced Dark Mode**:
    - The "How It Works" and "Hero" sections contained hardcoded dark backgrounds/gradients (e.g., `bg-gray-900`, `dark:bg-black`) that did not reset in Light Mode.
    - Tailwind's `dark:` modifier was interacting poorly with complex gradients in the Hero section, causing it to appear dark even without the `.dark` class.

2. **Input Component Artifacts**:
    - The shared `Input` component applies its `className` prop to the *outer wrapper* `div`, but `Login.tsx` and `Register.tsx` were passing styles intended for the *inner input* element (e.g., `bg-gray-50 border-gray-300`).
    - This resulted in the outer wrapper having a background and border, while the inner input also had its own default styles, creating a "box within a box" visual glitch.

3. **Inconsistent Global Variables**:
    - Several pages used arbitrary Tailwind colors (e.g., `bg-slate-50`) instead of the defined global CSS variables (`var(--bg-primary)`, `var(--text-primary)`), breaking the cohesive theme system.

## Resolution

### 1. Standardized Theme Variables

- Refactored `Home.tsx`, `Login.tsx`, and `Register.tsx` to strictly use the global CSS variables defined in `index.css`:
  - `bg-[var(--bg-primary)]` for main backgrounds.
  - `bg-[var(--bg-secondary)]` for cards and sections.
  - `text-[var(--text-primary)]` and `text-[var(--text-secondary)]` for typography.

### 2. Fixed Input Component Usage

- Removed the conflicting `className` props from `Input` component instances in `Login.tsx` and `Register.tsx`.
- Allowed the `Input` component's internal logic to handle standard focus/border states, eliminating the visual artifacts.

### 3. Simplified Home Page Hero

- Removed the complex `bg-gradient-to-b` from the Home Hero section.
- Enforced a flat `bg-[var(--bg-primary)]` to ensure 100% consistency with the active theme (Light or Dark).
- Updated "How It Works" step indicators to dynamically adapt colors based on the theme.

## Verification

- **Light Mode**: Verified that Home (Hero & Sections), Login, and Register pages display clean white/slate backgrounds with dark text. No dark artifacts remain.
- **Dark Mode**: Verified that all pages correctly switch to dark navy/slate backgrounds with light text.
- **Inputs**: Confirmed that input fields on Login/Register form are single-bordered and clean.
