# Design

Compact work-focused interface, restrained blue-gray navigation, square task cards, clear focus states, no decorative dashboard metrics. Rendered accessibility and mobile review pending.

## Interface contract
Prioritize dense, readable work surfaces over decorative dashboards. Use persistent project navigation, clear page hierarchy, compact board columns and contextual task details. Knowledge pages use a navigable tree and readable document width. Status color is supplemental to text. Use consistent spacing, typography, focus indicators and semantic controls. Avoid gradients, generic hero sections, gratuitous badges and excessive rounding. Support keyboard alternatives for drag/drop and reduced motion. Customer branding is configurable; developer attribution belongs in the footer. Review rendered desktop/mobile views and real workflows before claiming visual acceptance.

## Workbench redesign
Reference: https://igorsyrbu.github.io/openboard/ — persistent project navigation, compact board lanes and contextual work surfaces. Adapt to multi-user browser workflows rather than copying macOS assets. Use charcoal navigation, restrained evergreen action color, white content surfaces and system typography. Overview shows real workspace/task counts and recent tasks; workspace landing shows projects and team. Keep existing data and permissions. Browser screenshot and keyboard QA remain pending.

## Approved visual baseline
The Workbench design merged in PR #13 is the approved visual baseline. Preserve its existing palette, typography, sidebar, navigation, spacing, component styling and overall layout. New functionality must reuse existing visual patterns. Do not introduce a redesign or global theme changes without explicit owner approval. Accessibility and functional fixes should be narrowly scoped and preserve the visual identity.

## Layout rules (owner asked for this fix, December 2026)
The palette, sidebar and typography above stay. Every page has one heading with its main action beside it, then tabs for sibling pages (workspace: Projects, Connected apps; project: Tasks, Documentation). No loose links above headings. Panels hold lists edge to edge and pad everything else. Forms use the `form` class, with full-width fields and actions at the end. One green button per view; others are secondary. On phones the sidebar is a single bar with a Menu button. Check rendered desktop and phone views before merging.
