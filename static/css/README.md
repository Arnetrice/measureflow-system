# STH ERP V2 - CSS Organization

This directory contains all CSS files for the STH ERP V2 application.

## File Structure

```
static/css/
├── README.md                           # This documentation file
├── styles.css                          # Global styles and base styling
├── final_measure_sheet_styles.css      # Styles for final measure sheet interface
├── initial_measure_sheet_styles.css    # Styles for initial measure sheet interfaces (NEW)
├── order_processing_styles.css         # Styles for order processing
└── calendar.css                        # Calendar component styles
```

## CSS Files Overview

### `styles.css`
- **Purpose**: Global styles and base styling
- **Scope**: Application-wide styles, typography, colors, layout basics
- **Usage**: Included in all pages as the foundation

### `final_measure_sheet_styles.css`
- **Purpose**: Styles for the final measure sheet interface
- **Scope**: Final measure sheet specific styling
- **Usage**: Included in final measure interface pages

### `initial_measure_sheet_styles.css` (NEW)
- **Purpose**: Dedicated styles for initial measure sheet interface
- **Scope**: Initial measure sheet specific styling (moved from final_measure_sheet_styles.css)
- **Features**:
  - CSS variables and base styles
  - Header and navigation styles
  - Main content layout
  - Form sections and layout
  - Form groups and inputs
  - Line items styling
  - Review table styling
  - Action buttons
  - Product type selector
  - Accordion styles
  - Collapsible sections
  - Yes/No toggle styles
  - Conditional section visibility
  - Search section styling
  - Modal styles
  - Message styling
  - Responsive design
  - Utility classes

### `order_processing_styles.css`
- **Purpose**: Styles for order processing interface
- **Scope**: Order management and processing specific styling
- **Usage**: Included in order processing pages

### `calendar.css`
- **Purpose**: Calendar component styling
- **Scope**: Date picker and calendar functionality
- **Usage**: Included where calendar components are used

## Migration Notes

### Recent Changes (CSS Reorganization)
- **Renamed**: `measure_sheet_styles.css` → `initial_measure_sheet_styles.css`
- **Moved**: Header, navigation, and layout styles from `final_measure_sheet_styles.css` to `initial_measure_sheet_styles.css`
- **Removed**: Dependency on `final_measure_sheet_styles.css` for initial measure interface
- **Benefits**:
  - Better organization and maintainability
  - Reduced template file sizes
  - Centralized styling for initial measure sheet interface
  - Clearer separation between initial and final measure styles
  - Easier to update and modify styles

### Template Updates
- **Updated**: `templates/order_sheet.html`
  - Removed embedded `<style>` block
  - Added link to `initial_measure_sheet_styles.css`
- **Updated**: `templates/initial_measure_interface.html`
  - Removed embedded `<style>` block
  - Added link to `initial_measure_sheet_styles.css`

## Best Practices

### CSS Organization
1. **Global styles** in `styles.css`
2. **Feature-specific styles** in dedicated files
3. **No embedded styles** in HTML templates
4. **Consistent naming** conventions

### Responsive Design
- Mobile-first approach
- Breakpoints: 768px, 480px
- Flexible grid layouts
- Touch-friendly interface elements

### Color Scheme
- **Primary**: #8B0000 (Dark Red)
- **Secondary**: #6c757d (Gray)
- **Success**: #28a745 (Green)
- **Danger**: #dc3545 (Red)
- **Warning**: #ffc107 (Yellow)

### Typography
- **Headers**: 1.4rem, 1.2rem, 1.1rem
- **Body**: 14px, 16px
- **Small**: 12px
- **Font Weight**: 600 (semi-bold), normal

## Usage Guidelines

### Adding New Styles
1. **Global styles**: Add to `styles.css`
2. **Feature-specific**: Create new CSS file or add to existing feature file
3. **Component-specific**: Add to appropriate feature file

### Template Integration
```html
<!-- Include base styles -->
<link rel="stylesheet" href="/static/css/styles.css">

<!-- Include feature-specific styles -->
<link rel="stylesheet" href="/static/css/initial_measure_sheet_styles.css">
```

### CSS Classes
- Use semantic class names
- Follow BEM methodology when appropriate
- Maintain consistency across files
- Document complex selectors

## Maintenance

### Regular Tasks
- Review and consolidate duplicate styles
- Update responsive breakpoints as needed
- Ensure cross-browser compatibility
- Optimize for performance

### Performance Considerations
- Minimize CSS file sizes
- Use efficient selectors
- Avoid deep nesting
- Consider critical CSS for above-the-fold content

## Future Enhancements

### Planned Improvements
- CSS custom properties for theming
- Component-based CSS architecture
- CSS-in-JS for dynamic styling
- Automated CSS optimization

### Accessibility
- High contrast mode support
- Focus indicators
- Screen reader compatibility
- Keyboard navigation support 