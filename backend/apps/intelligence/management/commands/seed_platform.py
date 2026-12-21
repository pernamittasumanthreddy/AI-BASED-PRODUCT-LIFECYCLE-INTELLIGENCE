"""
Idempotent seed command populating organizations, all 5 user roles, 8 product categories,
materials, manufacturers, recycling facilities, 96 serialized products across all 13 lifecycle
stages, usage/maintenance/repair/refurbishment/recycling records, local synthetic ML datasets,
and all 5 trained ML models.
"""
from datetime import date, timedelta
import random

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.accounts.models import Organization, RoleChoices, User
from apps.audit.models import AuditLog, Notification, SystemSetting
from apps.catalog.models import Manufacturer, Material, ProductCategory
from apps.circularity.models import RecyclingFacility, RecyclingRecord, RefurbishmentRecord, SustainabilityMetric
from apps.intelligence.services import run_full_product_intelligence, train_and_register_models
from apps.operations.models import (
    ComponentReplacement,
    InspectionRecord,
    MaintenanceRecord,
    RepairRecord,
    UsageRecord,
)
from apps.products.models import (
    ConditionGrade,
    LifecycleStage,
    Product,
    ProductComponent,
    ProductLifecycleEvent,
    ProductOwnership,
    UsageIntensity,
)

CATEGORIES_DATA = [
    ("Laptops", "laptops", "LPT", 60, 1280, 290, 1.85, 12, True, "Laptop"),
    ("Smartphones", "smartphones", "SPH", 42, 780, 82, 0.21, 12, True, "Smartphone"),
    ("Batteries", "batteries", "BAT", 48, 320, 130, 3.40, 6, True, "BatteryCharging"),
    ("Computer components", "computer-components", "CMP", 72, 460, 110, 0.65, 18, False, "Cpu"),
    ("Household appliances", "household-appliances", "HAP", 120, 920, 380, 24.50, 12, False, "Home"),
    ("Industrial equipment", "industrial-equipment", "IND", 144, 5200, 1180, 68.00, 6, False, "Factory"),
    ("Electronic accessories", "electronic-accessories", "ACC", 40, 120, 24, 0.35, 18, True, "Headphones"),
    ("Office equipment", "office-equipment", "OFF", 84, 740, 210, 11.20, 12, False, "Printer"),
]

MANUFACTURERS_DATA = [
    ("NordicWorks Hardware", "Sweden", "Gothenburg", "ISO 9001, ISO 14001", 8.9),
    ("Helios Precision Systems", "Germany", "Munich", "ISO 9001, ISO 14001, ISO 45001", 8.4),
    ("Veridian Industrial", "Japan", "Osaka", "ISO 9001, ISO 14001", 8.2),
    ("Kestrel Electronics", "South Korea", "Suwon", "ISO 9001, R2v3 Partner", 7.6),
    ("Alder Creek Instruments", "United States", "Portland", "ISO 9001, ISO 14001", 8.7),
    ("Solstice Energy Labs", "Netherlands", "Eindhoven", "ISO 14001, EU Battery Pass", 9.1),
    ("Marigold Appliances", "Italy", "Milan", "ISO 9001, ISO 14001", 7.9),
    ("Boreal Compute Corp", "Canada", "Toronto", "ISO 9001, ISO 14001", 8.3),
]

MATERIALS_DATA = [
    ("Recycled Aluminum 6061", "ALU-6061", "Metal", "HIGH", 92.0, False, "", 9.1, 2.4),
    ("High-Purity Copper", "CU-99", "Metal", "HIGH", 95.0, False, "", 4.2, 8.8),
    ("Cold-Rolled Steel", "FE-CR", "Metal", "HIGH", 89.0, False, "", 1.9, 0.6),
    ("Lithium Cobalt Electrolyte", "LI-CO", "Battery Chemistry", "SPECIALIZED", 64.0, True, "Class 9 Flammable / Toxic", 11.5, 14.2),
    ("Gold Contact Alloy", "AU-CNT", "Precious Metal", "HIGH", 97.0, False, "", 18.0, 58.0),
    ("FR-4 PCB Substrate", "PCB-FR4", "Composite", "SPECIALIZED", 48.0, True, "Brominated Flame Retardants", 3.1, 3.2),
    ("Lead-Tin Legacy Solder", "PB-SN", "Metal Alloy", "SPECIALIZED", 40.0, True, "RoHS Restricted Heavy Metal", 2.4, 1.1),
    ("Neodymium Magnet Alloy", "ND-FE-B", "Rare Earth", "SPECIALIZED", 58.0, False, "", 14.0, 26.5),
    ("Polycarbonate Recycled ABS", "PC-ABS", "Polymer", "MEDIUM", 68.0, False, "", 2.8, 0.9),
    ("Tempered Borosilicate Glass", "GL-BOR", "Mineral", "MEDIUM", 76.0, False, "", 0.8, 0.4),
    ("Silicon Wafer Die", "SI-DIE", "Semiconductor", "LOW", 35.0, False, "", 6.4, 12.0),
    ("Nickel-Manganese-Cobalt Cathode", "NMC-811", "Battery Chemistry", "SPECIALIZED", 72.0, True, "Corrosive / Thermal Runaway Risk", 13.8, 19.5),
]

PRODUCT_NAMES = {
    "Laptops": ["TerraBook Pro 14", "FieldSlate X16 Workstation", "AlderNote Air 13", "Boreal Studio 15"],
    "Smartphones": ["Kestrel S9 Modular", "NordicFone M4", "Veridian Field 5G", "Solstice Pocket Pro"],
    "Batteries": ["LFP RackPack 48V", "Solstice Cell Module 100Wh", "VoltGuard UPS Pack", "E-Fleet Pack 2.4kWh"],
    "Computer components": ["NVMe Array Card 4TB", "Titan PSU 850W Modular", "Vector GPU Compute", "DDR5 ECC 64GB Kit"],
    "Household appliances": ["Marigold HeatPump Dryer", "AeroPure HEPA Tower", "SilentWash Front Loader", "ThermalCore Induction"],
    "Industrial equipment": ["ServoDrive CNC Controller", "Helios Laser Calibrator", "HydroFlow Variable Pump", "OptiSense PLC Rack"],
    "Electronic accessories": ["USB-C GaN Dock 140W", "StudioANC Headset", "Precision Ergonomic Hub", "Calibrated Display Arm"],
    "Office equipment": ["DuplexEco Laser Printer", "ScanFlow Sheetfeed Pro", "ConfBar 4K Array", "SmartUPS Office 1500"],
}

COMP_TEMPLATES = {
    "Laptops": [("Mainboard PCB", "PCB", "FR-4 PCB Substrate"), ("Li-ion Battery Pack", "Battery", "Lithium Cobalt Electrolyte"), ("Aluminum Chassis", "Enclosure", "Recycled Aluminum 6061"), ("Copper Heatpipe Cooler", "Thermal", "High-Purity Copper")],
    "Smartphones": [("Logic Board", "PCB", "FR-4 PCB Substrate"), ("Battery Cell", "Battery", "Lithium Cobalt Electrolyte"), ("Display Assembly", "Display", "Tempered Borosilicate Glass"), ("Frame Housing", "Enclosure", "Recycled Aluminum 6061")],
    "Batteries": [("NMC Cell Stack", "Battery", "Nickel-Manganese-Cobalt Cathode"), ("BMS Controller Board", "PCB", "FR-4 PCB Substrate"), ("Steel Containment Case", "Enclosure", "Cold-Rolled Steel")],
    "Computer components": [("Silicon Die Module", "Processor", "Silicon Wafer Die"), ("Copper Heatsink", "Thermal", "High-Purity Copper"), ("Gold Edge Connector", "Connector", "Gold Contact Alloy")],
    "Household appliances": [("Brushless Motor Assembly", "Motor", "Neodymium Magnet Alloy"), ("Power Control Board", "PCB", "FR-4 PCB Substrate"), ("Steel Drum / Shell", "Enclosure", "Cold-Rolled Steel")],
    "Industrial equipment": [("PLC Logic Module", "PCB", "Lead-Tin Legacy Solder"), ("High-Torque Actuator", "Motor", "Neodymium Magnet Alloy"), ("Heavy Steel Frame", "Enclosure", "Cold-Rolled Steel"), ("Copper Winding Coil", "Electrical", "High-Purity Copper")],
    "Electronic accessories": [("Polymer Outer Shell", "Enclosure", "Polycarbonate Recycled ABS"), ("Mini Control PCB", "PCB", "FR-4 PCB Substrate"), ("Backup Cell", "Battery", "Lithium Cobalt Electrolyte")],
    "Office equipment": [("Fuser Power Assembly", "Electrical", "High-Purity Copper"), ("Optical Scan Bar", "Optics", "Tempered Borosilicate Glass"), ("Chassis Shell", "Enclosure", "Polycarbonate Recycled ABS")],
}


class Command(BaseCommand):
    help = "Seed local database with complete Product Lifecycle Intelligence demo data and train local ML models."

    def add_arguments(self, parser):
        parser.add_argument("--retrain", action="store_true", help="Force retrain all local ML models.")

    def handle(self, *args, **options):
        rng = random.Random(2026)

        with transaction.atomic():
            org_main, _ = Organization.objects.get_or_create(
                slug="veridian-circular-corp",
                defaults={
                    "name": "Veridian Circular Technologies",
                    "industry": "Enterprise Hardware & Circular Manufacturing",
                    "country": "Germany",
                    "city": "Munich",
                    "contact_email": "ops@veridian.local",
                    "sustainability_target_pct": 82.0,
                },
            )
            org_partner, _ = Organization.objects.get_or_create(
                slug="nordic-campus-fleet",
                defaults={
                    "name": "Nordic Campus Asset Fleet",
                    "industry": "Education & Research Infrastructure",
                    "country": "Sweden",
                    "city": "Gothenburg",
                    "contact_email": "fleet@nordic.local",
                    "sustainability_target_pct": 78.0,
                },
            )

            users_spec = [
                ("admin@lifecycle.local", "LifecycleAdmin!2026", "Elena", "Vance", RoleChoices.SUPER_ADMIN, org_main, "Chief Platform Administrator", ""),
                ("orgadmin@lifecycle.local", "OrgAdmin!2026", "Marcus", "Lindqvist", RoleChoices.ORG_ADMIN, org_main, "Fleet Operations Director", ""),
                ("engineer@lifecycle.local", "Engineer!2026", "Priya", "Nair", RoleChoices.MAINTENANCE_ENGINEER, org_main, "Lead Hardware Diagnostics Engineer", "Power Electronics & Thermal"),
                ("sustainability@lifecycle.local", "Sustain!2026", "Hannah", "Bergstrom", RoleChoices.SUSTAINABILITY_MANAGER, org_main, "Head of Circular Economy", "LCA & WEEE Compliance"),
                ("owner@lifecycle.local", "Owner!2026", "David", "Okonkwo", RoleChoices.CUSTOMER, org_partner, "Department Equipment Owner", ""),
            ]
            created_users = {}
            for email, pw, fn, ln, role, org, title, spec in users_spec:
                user, created = User.objects.get_or_create(
                    email=email,
                    defaults={
                        "username": email,
                        "first_name": fn,
                        "last_name": ln,
                        "role": role,
                        "organization": org,
                        "job_title": title,
                        "specialization": spec,
                        "is_staff": role == RoleChoices.SUPER_ADMIN,
                        "is_superuser": role == RoleChoices.SUPER_ADMIN,
                    },
                )
                if created:
                    user.set_password(pw)
                    user.save()
                created_users[role] = user

            categories = {}
            for name, slug, code, life, cost, co2, weight, maint_int, has_batt, icon in CATEGORIES_DATA:
                cat, _ = ProductCategory.objects.get_or_create(
                    slug=slug,
                    defaults={
                        "name": name,
                        "code": code,
                        "description": f"Lifecycle intelligence profile for {name.lower()}.",
                        "expected_lifespan_months": life,
                        "avg_replacement_cost": cost,
                        "avg_embodied_co2_kg": co2,
                        "avg_weight_kg": weight,
                        "maintenance_interval_months": maint_int,
                        "supports_battery_health": has_batt,
                        "icon_name": icon,
                        "custom_attributes_schema": {"voltage_rating": "string", "firmware_version": "string", "ip_rating": "string"},
                    },
                )
                categories[name] = cat

            manufacturers = []
            for name, country, loc, iso, rep in MANUFACTURERS_DATA:
                m, _ = Manufacturer.objects.get_or_create(
                    name=name,
                    defaults={"country": country, "facility_location": loc, "iso_certifications": iso, "repairability_index": rep},
                )
                manufacturers.append(m)

            materials = {}
            for name, code, mclass, recyc, rate, haz, haz_cls, co2_sav, val_kg in MATERIALS_DATA:
                mat, _ = Material.objects.get_or_create(
                    code=code,
                    defaults={
                        "name": name,
                        "material_class": mclass,
                        "recyclability": recyc,
                        "recovery_rate_pct": rate,
                        "is_hazardous": haz,
                        "hazard_classification": haz_cls,
                        "handling_guidelines": "Process only via certified hazardous recovery partner." if haz else "Standard mechanical & hydrometallurgical sorting.",
                        "co2_saved_per_kg_recycled": co2_sav,
                        "recovery_value_per_kg_usd": val_kg,
                    },
                )
                materials[name] = mat

            facilities = []
            for fname, cert, city, country, haz, batt, rate in [
                ("GreenCore Circular Recovery", "R2v3 / ISO 14001", "Munich", "Germany", True, True, 88.5),
                ("NordicMetal Reclamation Hub", "e-Stewards / WEEELABEX", "Malmo", "Sweden", True, True, 91.2),
                ("ReClaim Electronics Center", "ISO 14001", "Rotterdam", "Netherlands", False, True, 81.0),
                ("Pacific SafeDispose Labs", "R2v3 / Hazardous Licensed", "Osaka", "Japan", True, True, 84.8),
            ]:
                fac, _ = RecyclingFacility.objects.get_or_create(
                    name=fname,
                    defaults={
                        "certification": cert,
                        "city": city,
                        "country": country,
                        "accepts_hazardous": haz,
                        "accepts_batteries": batt,
                        "material_recovery_rate_pct": rate,
                        "contact_email": f"intake@{fname.lower().replace(' ', '')}.local",
                    },
                )
                facilities.append(fac)

            SystemSetting.objects.get_or_create(
                key="offline_policy",
                defaults={"value": {"external_apis_enabled": False, "local_ml_only": True, "version": "1.0.0"}, "description": "Guarantees zero external API dependency."},
            )

        self.stdout.write("Training local ML models (Random Forest, XGBoost, Gradient Boosting, Decision Tree)...")
        ml_summary = train_and_register_models(force_regenerate=options["retrain"])
        self.stdout.write(self.style.SUCCESS(
            f"ML ready: best regressor={ml_summary['best_regressor']}, best classifier={ml_summary['best_classifier']}"
        ))

        if Product.objects.count() >= 90:
            self.stdout.write(self.style.WARNING("Products already seeded; skipping duplicate product creation."))
            return

        self.stdout.write("Seeding 96 realistic products with lifecycle histories, components, operations, and predictions...")
        today = date.today()
        stages_cycle = [
            LifecycleStage.PRODUCT_ASSEMBLY,
            LifecycleStage.QUALITY_INSPECTION,
            LifecycleStage.DISTRIBUTION,
            LifecycleStage.PURCHASE,
            LifecycleStage.ACTIVE_USAGE,
            LifecycleStage.ACTIVE_USAGE,
            LifecycleStage.ACTIVE_USAGE,
            LifecycleStage.MAINTENANCE,
            LifecycleStage.REPAIR,
            LifecycleStage.REFURBISHMENT,
            LifecycleStage.REUSE,
            LifecycleStage.RECYCLING,
        ]

        idx = 1
        for cat_name, cat in categories.items():
            for j in range(12):
                mfg = manufacturers[(idx + j) % len(manufacturers)]
                org = org_main if j % 3 != 0 else org_partner
                owner = created_users[RoleChoices.CUSTOMER] if j % 3 == 0 else created_users[RoleChoices.ORG_ADMIN]
                age_days = rng.randint(120, int(cat.expected_lifespan_months * 30.4 * 0.95))
                mfg_date = today - timedelta(days=age_days + rng.randint(25, 90))
                pur_date = today - timedelta(days=age_days)
                war_date = pur_date + timedelta(days=730 if cat.expected_lifespan_months >= 60 else 365)
                stage = stages_cycle[(idx + j) % len(stages_cycle)]
                intensity = rng.choice([UsageIntensity.LIGHT, UsageIntensity.MODERATE, UsageIntensity.MODERATE, UsageIntensity.HEAVY, UsageIntensity.CONTINUOUS])
                price = float(cat.avg_replacement_cost) * rng.uniform(0.85, 1.25)
                product_name = PRODUCT_NAMES[cat_name][j % len(PRODUCT_NAMES[cat_name])]
                code = f"PLI-{cat.code}-{idx:05d}"

                product = Product.objects.create(
                    product_code=code,
                    name=product_name,
                    category=cat,
                    manufacturer=mfg,
                    organization=org,
                    owner=owner,
                    assigned_engineer=created_users[RoleChoices.MAINTENANCE_ENGINEER],
                    model_number=f"{cat.code}-{rng.randint(200, 999)}",
                    serial_number=f"SN-{cat.code}-{2021 + (j % 5)}-{idx:05d}",
                    manufacturing_location=f"{mfg.facility_location}, {mfg.country}",
                    manufacturing_date=mfg_date,
                    purchase_date=pur_date,
                    warranty_expiry=war_date,
                    purchase_price_usd=round(price, 2),
                    estimated_replacement_cost_usd=round(float(cat.avg_replacement_cost), 2),
                    weight_kg=round(float(cat.avg_weight_kg) * rng.uniform(0.88, 1.15), 3),
                    initial_condition=ConditionGrade.EXCELLENT,
                    current_condition=ConditionGrade.GOOD,
                    usage_intensity=intensity,
                    lifecycle_status=stage,
                    latest_battery_health_pct=round(rng.uniform(54.0, 98.0), 1) if cat.supports_battery_health else None,
                    is_refurbished=(stage in (LifecycleStage.REFURBISHMENT, LifecycleStage.REUSE)),
                    notes=f"Seeded lifecycle asset tracked under {org.name}.",
                )

                # Ownership record
                ProductOwnership.objects.create(
                    product=product,
                    owner=owner,
                    owner_name=owner.get_full_name() or owner.email,
                    organization=org,
                    acquired_date=pur_date,
                    transfer_reason="Enterprise procurement registration",
                    is_current=True,
                )

                # Lifecycle history events
                timeline_seq = [
                    (LifecycleStage.RAW_MATERIAL_SOURCING, mfg_date - timedelta(days=45), "Certified raw material batch sourced"),
                    (LifecycleStage.COMPONENT_MANUFACTURING, mfg_date - timedelta(days=20), f"Sub-assemblies built for {product.model_number}"),
                    (LifecycleStage.PRODUCT_ASSEMBLY, mfg_date, f"Assembled at {mfg.facility_location}"),
                    (LifecycleStage.QUALITY_INSPECTION, mfg_date + timedelta(days=5), "Final factory QA & safety verification passed"),
                    (LifecycleStage.DISTRIBUTION, mfg_date + timedelta(days=18), f"Dispatched to {org.city} distribution center"),
                    (LifecycleStage.PURCHASE, pur_date, f"Acquired by {org.name}"),
                    (LifecycleStage.ACTIVE_USAGE, pur_date + timedelta(days=4), "Commissioned into active service"),
                ]
                for st, dt, title in timeline_seq:
                    ProductLifecycleEvent.objects.create(
                        product=product, stage=st, event_date=dt, title=title,
                        location=f"{org.city}, {org.country}", recorded_by=created_users[RoleChoices.ORG_ADMIN],
                    )

                # Components with dependency chain
                templates = COMP_TEMPLATES[cat_name]
                parent_comp = None
                for c_idx, (cname, ctype, mat_name) in enumerate(templates):
                    mat = materials[mat_name]
                    wear = age_days / max(cat.expected_lifespan_months * 30.4, 30)
                    c_health = round(max(22.0, min(99.0, 96.0 - wear * rng.uniform(22, 62))), 1)
                    comp = ProductComponent.objects.create(
                        product=product,
                        name=cname,
                        component_type=ctype,
                        part_number=f"PT-{cat.code}-{c_idx+1}{rng.randint(10, 99)}",
                        serial_number=f"C-{idx:04d}-{c_idx+1}",
                        material=mat,
                        depends_on=parent_comp if c_idx == 1 else None,
                        weight_grams=round(float(product.weight_kg) * 1000 / len(templates), 1),
                        health_score=c_health,
                        installed_date=mfg_date,
                        expected_lifespan_months=int(cat.expected_lifespan_months * rng.uniform(0.75, 1.1)),
                        replacement_cost_usd=round(float(cat.avg_replacement_cost) * rng.uniform(0.08, 0.24), 2),
                        is_hazardous=mat.is_hazardous,
                        is_recyclable=mat.recyclability != "NON_RECYCLABLE",
                        is_reusable=c_health >= 65,
                        is_available_in_stock=rng.random() > 0.12,
                        status="DEGRADED" if c_health < 55 else "ACTIVE",
                    )
                    if c_idx == 0:
                        parent_comp = comp

                # Usage records (2 recent logs)
                for u_step in range(2):
                    u_date = today - timedelta(days=u_step * 45 + rng.randint(1, 14))
                    UsageRecord.objects.create(
                        product=product,
                        recorded_by=owner,
                        recorded_date=u_date,
                        daily_usage_hours=round(rng.uniform(2.5, 14.5), 1),
                        operating_cycles=int((age_days / 30) * rng.uniform(20, 48)) - u_step * 25,
                        usage_intensity=intensity,
                        avg_temperature_c=round(rng.uniform(29, 68), 1),
                        battery_health_pct=product.latest_battery_health_pct,
                        performance_condition=ConditionGrade.GOOD if age_days < 700 else ConditionGrade.MODERATE,
                        physical_condition=ConditionGrade.GOOD,
                    )

                # Maintenance & Inspections
                m_status = rng.choice(["COMPLETED", "COMPLETED", "SCHEDULED", "IN_PROGRESS", "OVERDUE"])
                m_date = today - timedelta(days=rng.randint(10, 180)) if m_status == "COMPLETED" else today + timedelta(days=rng.randint(3, 45))
                MaintenanceRecord.objects.create(
                    product=product,
                    assigned_engineer=created_users[RoleChoices.MAINTENANCE_ENGINEER],
                    maintenance_type=rng.choice(["PREVENTIVE", "CLEANING", "CALIBRATION", "INSPECTION"]),
                    title=f"Periodic {cat.name.rstrip('s')} Diagnostic Service",
                    priority=rng.choice(["LOW", "MEDIUM", "HIGH", "CRITICAL"]),
                    status=m_status,
                    scheduled_date=m_date,
                    completed_date=m_date if m_status == "COMPLETED" else None,
                    cost_usd=round(rng.uniform(45, 210), 2),
                    downtime_hours=round(rng.uniform(1.0, 8.0), 1),
                    health_before=68.0,
                    health_after=81.0 if m_status == "COMPLETED" else None,
                    outcome_notes="Thermal paste refreshed and diagnostics cleared." if m_status == "COMPLETED" else "",
                )

                InspectionRecord.objects.create(
                    product=product,
                    inspector=created_users[RoleChoices.MAINTENANCE_ENGINEER],
                    inspection_date=today - timedelta(days=rng.randint(15, 220)),
                    overall_condition=rng.choice([ConditionGrade.EXCELLENT, ConditionGrade.GOOD, ConditionGrade.MODERATE, ConditionGrade.POOR]),
                    structural_score=round(rng.uniform(62, 97), 1),
                    electrical_score=round(rng.uniform(55, 96), 1),
                    thermal_score=round(rng.uniform(52, 95), 1),
                    safety_passed=rng.random() > 0.08,
                    component_replacement_needed=rng.random() < 0.25,
                    findings="Standard wear assessment completed per ISO service protocol.",
                )

                # Repairs for older assets
                if age_days > 300 and rng.random() < 0.65:
                    rep_count = rng.randint(1, 3)
                    for r_i in range(rep_count):
                        RepairRecord.objects.create(
                            product=product,
                            engineer=created_users[RoleChoices.MAINTENANCE_ENGINEER],
                            repair_date=today - timedelta(days=rng.randint(15, age_days - 30)),
                            fault_summary=rng.choice(["Thermal throttling & fan noise", "Power regulator drift", "Battery capacity drop", "Connector oxidation", "Sensor calibration error"]),
                            root_cause="Normal operational wear under elevated thermal load.",
                            action_taken="Replaced worn sub-assembly and verified under load test.",
                            severity=rng.choice(["MINOR", "MODERATE", "MAJOR", "CRITICAL"]),
                            repair_cost_usd=round(rng.uniform(65, 340), 2),
                            labor_hours=round(rng.uniform(1.0, 5.0), 1),
                            downtime_hours=round(rng.uniform(2.0, 28.0), 1),
                            was_successful=rng.random() > 0.1,
                            warranty_covered=r_i == 0 and age_days < 450,
                        )
                    first_comp = product.components.first()
                    if first_comp and rng.random() < 0.45:
                        ComponentReplacement.objects.create(
                            product=product,
                            component=first_comp,
                            component_name=first_comp.name,
                            performed_by=created_users[RoleChoices.MAINTENANCE_ENGINEER],
                            replacement_date=today - timedelta(days=rng.randint(20, 240)),
                            old_part_serial=f"OLD-{idx:04d}",
                            new_part_serial=f"NEW-{idx:04d}",
                            cost_usd=first_comp.replacement_cost_usd,
                            reason="Preventive swap due to declining health score.",
                            old_part_disposition=rng.choice(["RECYCLE", "REFURBISH", "REUSE"]),
                        )

                # Refurbishment record
                if stage in (LifecycleStage.REFURBISHMENT, LifecycleStage.REUSE) or (j % 5 == 0):
                    r_status = "REUSED" if stage == LifecycleStage.REUSE else ("COMPLETED" if stage == LifecycleStage.REFURBISHMENT else "EVALUATED")
                    RefurbishmentRecord.objects.create(
                        product=product,
                        managed_by=created_users[RoleChoices.SUSTAINABILITY_MANAGER],
                        status=r_status,
                        is_eligible=True,
                        required_components=[c.name for c in product.components.all()[:2]],
                        estimated_cost_usd=round(float(cat.avg_replacement_cost) * 0.22, 2),
                        actual_cost_usd=round(float(cat.avg_replacement_cost) * 0.20, 2) if r_status in ("COMPLETED", "REUSED") else 0,
                        predicted_lifespan_gain_months=round(rng.uniform(18, 36), 1),
                        post_refurb_health_score=round(rng.uniform(82, 93), 1) if r_status in ("COMPLETED", "REUSED") else None,
                        reuse_suitability_score=round(rng.uniform(72, 95), 1),
                        certification_grade=rng.choice(["Grade A+", "Grade A", "Grade B"]),
                        start_date=today - timedelta(days=rng.randint(15, 140)),
                        completed_date=today - timedelta(days=rng.randint(1, 14)) if r_status in ("COMPLETED", "REUSED") else None,
                        notes="Full ultrasonic clean, thermal service, battery recalibration, and QC certification.",
                    )

                # Recycling record
                if stage == LifecycleStage.RECYCLING:
                    has_haz = product.components.filter(is_hazardous=True).exists()
                    fac = facilities[0] if has_haz else facilities[idx % len(facilities)]
                    wt = float(product.weight_kg)
                    rec_kg = round(wt * float(fac.material_recovery_rate_pct) / 100.0, 3)
                    RecyclingRecord.objects.create(
                        product=product,
                        facility=fac,
                        processed_by=created_users[RoleChoices.SUSTAINABILITY_MANAGER],
                        processed_date=today - timedelta(days=rng.randint(5, 90)),
                        disposition_type="HAZARDOUS_TREATMENT" if has_haz else "COMPONENT_HARVEST",
                        total_weight_kg=wt,
                        recovered_material_kg=rec_kg,
                        reusable_components_count=rng.randint(1, 3),
                        contains_hazardous_materials=has_haz,
                        hazardous_handling_verified=has_haz,
                        estimated_co2_saved_kg=round(float(cat.avg_embodied_co2_kg) * 0.42, 2),
                        recovery_value_usd=round(rec_kg * rng.uniform(4.5, 16.0), 2),
                        certificate_reference=f"CERT-{fac.name[:3].upper()}-{idx:05d}",
                        disposal_documentation="Material manifest logged and verified under R2v3/WEEE chain of custody.",
                    )

                # Execute real local ML intelligence for each product
                run_full_product_intelligence(product, user=created_users[RoleChoices.SUPER_ADMIN])
                idx += 1

        # Monthly sustainability historical snapshots
        for m_offset in range(5, -1, -1):
            label = (today - timedelta(days=m_offset * 30)).strftime("%Y-%m")
            SustainabilityMetric.objects.get_or_create(
                period_label=label,
                defaults={
                    "products_reused": 4 + (5 - m_offset) * 2,
                    "products_refurbished": 6 + (5 - m_offset) * 2,
                    "products_recycled": 3 + (5 - m_offset),
                    "products_disposed": 1,
                    "estimated_material_recovered_kg": round(48 + (5 - m_offset) * 18.5, 2),
                    "estimated_waste_avoided_kg": round(112 + (5 - m_offset) * 32.0, 2),
                    "estimated_lifecycle_extension_months": round(140 + (5 - m_offset) * 48.0, 1),
                    "estimated_co2_saved_kg": round(1280 + (5 - m_offset) * 460.0, 2),
                },
            )

        # Sample notifications & audit entries
        for role_user in created_users.values():
            Notification.objects.get_or_create(
                recipient=role_user,
                title="Local ML Models Trained & Verified",
                defaults={
                    "message": "All 5 local lifecycle models (Random Forest, XGBoost, Gradient Boosting, Decision Tree, RF Classifier) are active with zero external APIs.",
                    "severity": "success",
                    "category": "ml",
                    "link": "/app/intelligence",
                },
            )
            Notification.objects.get_or_create(
                recipient=role_user,
                title="High-Risk Asset Inspection Alert",
                defaults={
                    "message": "Several aging assets crossed the elevated failure-risk threshold and require preventive inspection.",
                    "severity": "warning",
                    "category": "maintenance",
                    "link": "/app/maintenance",
                },
            )

        AuditLog.objects.get_or_create(
            action="PLATFORM_SEEDED",
            entity_type="System",
            defaults={
                "actor": created_users[RoleChoices.SUPER_ADMIN],
                "summary": "Seeded 96 products across 8 categories, 5 user roles, and trained 5 local ML models.",
            },
        )

        self.stdout.write(self.style.SUCCESS("Seed complete! 96 products, 5 roles, and 5 local ML models are ready."))
