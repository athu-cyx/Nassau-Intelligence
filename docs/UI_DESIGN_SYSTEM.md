# Nassau Intelligence - Design System

Institution: Unified Mentor

## Design Direction

Professional financial analytics interface.

Matte black and graphite surfaces with white typography.

Restrained blue, green, amber and red semantic accents.

## Branding

Custom Nassau Intelligence vector monogram.

Branding does not include internship project numbering.

## Interface Components

- Shared sidebar navigation
- Active page highlighting
- Compact application header
- Global filter context
- Financial KPI cards
- Interactive chart panels
- Analytical data tables
- CSV export controls

## Motion

- Page header entrance
- Staggered financial card entrance
- Chart panel fade-in
- Card hover elevation
- Navigation transitions
- Reduced-motion accessibility rules

Animations do not modify financial values.

## Responsive Design

Desktop, tablet and mobile CSS breakpoints are defined.

Native Streamlit widgets remain functional.

## Source Files

- assets/branding/logo.svg
- assets/styles/dashboard.css
- assets/styles/premium.css
- src/ui/layout.py
- src/ui/navigation.py
- src/ui/components.py

## Limitations

The implementation uses Streamlit native components and CSS.

Some styling selectors depend on Streamlit frontend markup.

Automated tests verify rendering, navigation, CSS presence
and financial calculations, not visual appearance.

Manual browser, mobile and accessibility checks remain
part of the next comprehensive testing stage.