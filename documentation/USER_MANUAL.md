# User Manual — AI-Based Product Lifecycle Intelligence

## Quick Navigation
Press **`Ctrl+K`** inside the authenticated workspace to open the Command Palette and jump to any module or search products by name/serial.

## Role Guides

### 1. Super Administrator (`admin@lifecycle.local`)
- Manage organizations, user accounts, and dynamic product categories under **Admin**.
- Retrain all 5 local ML models inside **ML Studio**.
- Review platform-wide audit trails and export global PDF/CSV reports.

### 2. Organization Administrator (`orgadmin@lifecycle.local`)
- Register single products or bulk-import fleets via CSV inside **Products**.
- Track warranty status, open maintenance orders, and high-risk watchlists.
- Generate organizational executive PDF and CSV reports.

### 3. Maintenance Engineer (`engineer@lifecycle.local`)
- Prioritize the **Critical Queue** on the Diagnostics Workbench.
- Schedule preventive maintenance, mark orders completed (automatically appends `MAINTENANCE` lifecycle events and refreshes ML scores), log repairs, and swap components.

### 4. Sustainability Manager (`sustainability@lifecycle.local`)
- Evaluate refurbishment eligibility and track certified Grade A/B restorations.
- Route end-of-life assets to certified recycling facilities. Hazardous components are automatically blocked from non-certified facilities.
- Review modeled CO₂e savings and explicitly documented estimation assumptions.

### 5. Customer / Product Owner (`owner@lifecycle.local`)
- Register purchased products, inspect remaining useful life, and view health rings.
- Submit periodic usage updates (hours, cycles, temperature, battery health).
- Review personalized repair-vs-replace recommendations and service history.
