import json
import random
import os
from faker import Faker
from datetime import datetime, timedelta

fake = Faker('en_US')

# Use a counter for sequential ID generation to ensure uniqueness
id_counters = {}
def generate_id(prefix: str) -> str:
    """Generates a sequential ID string with a prefix."""
    if prefix not in id_counters:
        id_counters[prefix] = 0
    id_counters[prefix] += 1
    return f"{prefix}_{id_counters[prefix]:04d}"

def generate_user_roles():
    return [
        {"role_id": "role_admin", "name": "System Administrator", "permissions": ["full_access"]},
        {"role_id": "role_procurement", "name": "Procurement Manager", "permissions": ["create_po", "modify_po", "cancel_po", "view_po", "view_inventory", "create_rma"]},
        {"role_id": "role_warehouse", "name": "Warehouse Manager", "permissions": ["view_inventory", "report_discrepancy", "track_shipment", "view_so"]},
        {"role_id": "role_sales", "name": "Sales Representative", "permissions": ["create_so", "modify_so", "view_so", "track_shipment"]},
        {"role_id": "role_logistics", "name": "Logistics Coordinator", "permissions": ["track_shipment", "view_shipment_docs", "create_shipment"]}
    ]

def generate_users(roles, num_users=50):
    users = []
    
    # Calculate date range: 6 months ago to now
    now = datetime.now()
    six_months_ago = now - timedelta(days=180)
    
    # Guarantee at least one user for each role
    for i, role in enumerate(roles):
        full_name = fake.name()
        first_name = full_name.split()[0].lower()
        last_name = full_name.split()[-1].lower()
        
        users.append({
            "user_id": generate_id("user"),
            "username": f"{first_name}.{last_name}{random.randint(1, 99)}",
            "full_name": full_name,
            "role_id": role['role_id'],
            "email": f"{first_name}.{last_name}@company.com",
            "default_location_id": f"loc_{random.randint(1, 3):04d}",  # Will be set properly later
            "active": True,
            "created_at": fake.date_time_between(start_date=six_months_ago, end_date=now).isoformat() + 'Z'
        })
    
    # Generate remaining users
    role_ids = [r["role_id"] for r in roles]
    for i in range(len(roles), num_users):
        full_name = fake.name()
        first_name = full_name.split()[0].lower()
        last_name = full_name.split()[-1].lower()
        
        users.append({
            "user_id": generate_id("user"),
            "username": f"{first_name}.{last_name}{random.randint(1, 99)}",
            "full_name": full_name,
            "role_id": random.choice(role_ids),
            "email": f"{first_name}.{last_name}@company.com",
            "default_location_id": f"loc_{random.randint(1, 3):04d}",
            "active": fake.boolean(chance_of_getting_true=90),
            "created_at": fake.date_time_between(start_date=six_months_ago, end_date=now).isoformat() + 'Z'
        })
    
    return users

def generate_partners(num_partners=30):
    partners = []
    partner_types = ["SUPPLIER", "CUSTOMER", "LOGISTICS_PROVIDER", "WAREHOUSE_PARTNER"]
    
    for i in range(num_partners):
        partner_type = random.choice(partner_types)
        partners.append({
            "partner_id": generate_id("partner"),
            "partner_type": partner_type,
            "legal_name": fake.company(),
            "tax_identifier": f"{random.randint(10, 99)}-{random.randint(1000000, 9999999)}",
            "status": random.choice(["ACTIVE", "INACTIVE", "PENDING_REVIEW"]),
            "primary_contact_email": fake.company_email()
        })
    
    return partners

def generate_partner_details(partners):
    supplier_details = []
    customer_details = []
    logistics_details = []
    warehouse_details = []
    
    for partner in partners:
        partner_id = partner["partner_id"]
        partner_type = partner["partner_type"]
        
        if partner_type == "SUPPLIER":
            supplier_details.append({
                "partner_id": partner_id,
                "compliance_status": random.choice(["COMPLIANT", "NON_COMPLIANT"]),
                "default_lead_time_days": random.randint(5, 30)
            })
        
        elif partner_type == "CUSTOMER":
            customer_details.append({
                "partner_id": partner_id,
                "credit_status": random.choice(["APPROVED", "ON_HOLD", "REJECTED"]),
                "kyc_status": random.choice(["VERIFIED", "PENDING", "FAILED"])
            })
        
        elif partner_type == "LOGISTICS_PROVIDER":
            logistics_details.append({
                "partner_id": partner_id,
                "supported_modes": random.choice(["AIR", "SEA", "LAND", "MULTIMODAL"]),
                "performance_rating": round(random.uniform(3.0, 5.0), 2)
            })
        
        elif partner_type == "WAREHOUSE_PARTNER":
            warehouse_details.append({
                "partner_id": partner_id,
                "storage_capacity_m3": round(random.uniform(1000.0, 100000.0), 2),
                "handles_hazardous_materials": fake.boolean(chance_of_getting_true=30)
            })
    
    return supplier_details, customer_details, logistics_details, warehouse_details

def generate_products(num_products=40):
    products = []
    categories = ["RAW_MATERIAL", "FINISHED_GOOD", "COMPONENT", "SERVICE"]
    
    for i in range(num_products):
        category = random.choice(categories)
        
        if category == "RAW_MATERIAL":
            name = f"{fake.word().title()} Raw Material"
        elif category == "FINISHED_GOOD":
            name = f"{fake.word().title()} Device"
        elif category == "COMPONENT":
            name = f"{fake.word().title()} Component"
        else:  # SERVICE
            name = f"{fake.word().title()} Service"
        
        products.append({
            "product_id": generate_id("prod"),  # Add surrogate ID for sanity checker
            "sku": f"{category[:3]}-{i+1:04d}",  # Keep business key
            "name": name,
            "product_category": category,
            "standard_cost": round(random.uniform(10.0, 1000.0), 2)
        })
    
    return products

def generate_product_suppliers(products, partners):
    product_suppliers = []
    suppliers = [p for p in partners if p["partner_type"] == "SUPPLIER" and p["status"] == "ACTIVE"]
    
    if not suppliers:
        return product_suppliers
    
    # Each product should have at least one supplier
    for product in products:
        # Randomly assign 1-3 suppliers per product
        num_suppliers = random.randint(1, min(3, len(suppliers)))
        chosen_suppliers = random.sample(suppliers, num_suppliers)
        
        for supplier in chosen_suppliers:
            product_suppliers.append({
                "product_supplier_id": generate_id("ps"),
                "sku": product["sku"],
                "supplier_id": supplier["partner_id"],
                "supplier_sku": f"SUP-{fake.word().upper()}-{random.randint(100, 999)}",
                "cost": round(product["standard_cost"] * random.uniform(0.8, 1.2), 2),
                "lead_time_days": random.randint(7, 45)
            })
    
    return product_suppliers

def generate_warehouses(partners):
    warehouses = []
    warehouse_partners = [p for p in partners if p["partner_type"] == "WAREHOUSE_PARTNER"]
    
    # Company-owned warehouses
    for i in range(3):
        warehouses.append({
            "location_id": generate_id("loc"),
            "partner_id": None,
            "name": f"{fake.city()} Distribution Center",
            "address": fake.street_address(),
            "city": fake.city(),
            "country": "USA"
        })
    
    # Partner warehouses
    for partner in warehouse_partners[:5]:  # Limit to 5 partner warehouses
        warehouses.append({
            "location_id": generate_id("loc"),
            "partner_id": partner["partner_id"],
            "name": f"{partner['legal_name']} Facility",
            "address": fake.street_address(),
            "city": fake.city(),
            "country": random.choice(["USA", "Canada", "Mexico"])
        })
    
    return warehouses

def generate_inventory(products, warehouses):
    inventory = []
    
    for product in products:
        # Each product appears in 1-3 warehouses
        num_locations = random.randint(1, min(3, len(warehouses)))
        chosen_warehouses = random.sample(warehouses, num_locations)
        
        for warehouse in chosen_warehouses:
            on_hand = random.randint(0, 1000)
            reserved = random.randint(0, min(on_hand, 100))
            available = on_hand - reserved
            
            inventory.append({
                "inventory_id": generate_id("inv"),
                "sku": product["sku"],
                "location_id": warehouse["location_id"],
                "on_hand_qty": on_hand,
                "available_qty": available,
                "on_order_qty": random.randint(0, 500)
            })
    
    return inventory

def generate_purchase_orders(partners, warehouses, num_pos=25):
    purchase_orders = []
    suppliers = [p for p in partners if p["partner_type"] == "SUPPLIER"]
    
    if not suppliers:
        return purchase_orders
    
    statuses = ["DRAFT", "PENDING_APPROVAL", "APPROVED", "SENT", "ACKNOWLEDGED", 
                "IN_TRANSIT", "PARTIALLY_RECEIVED", "RECEIVED", "CLOSED", "CANCELLED"]
    
    # Calculate explicit date ranges
    now = datetime.now()
    six_months_ago = now - timedelta(days=180)
    two_weeks_ago = now - timedelta(days=14)
    
    for i in range(num_pos):
        # Creation date from 6 months ago to 2 weeks ago
        creation_date = fake.date_between(start_date=six_months_ago.date(), end_date=two_weeks_ago.date())
        # Delivery date 1-8 weeks after creation
        delivery_start = creation_date + timedelta(days=7)
        delivery_end = creation_date + timedelta(days=56)
        delivery_date = fake.date_between(start_date=delivery_start, end_date=delivery_end)
        
        purchase_orders.append({
            "purchase_order_id": generate_id("po"),  # Add surrogate ID for sanity checker
            "po_number": f"PO-{creation_date.year}-{i+1:04d}",  # Keep business key
            "supplier_id": random.choice(suppliers)["partner_id"],
            "location_id": random.choice(warehouses)["location_id"],
            "status": random.choice(statuses),
            "creation_date": creation_date.isoformat(),
            "requested_delivery_date": delivery_date.isoformat()
        })
    
    return purchase_orders

def generate_purchase_order_items(purchase_orders, product_suppliers):
    po_items = []
    
    if not product_suppliers:
        return po_items
    
    for po in purchase_orders:
        # Each PO has 1-5 line items
        num_items = random.randint(1, 5)
        
        # Get suppliers for this PO
        po_supplier_id = po["supplier_id"]
        available_products = [ps for ps in product_suppliers if ps["supplier_id"] == po_supplier_id]
        
        if not available_products:
            continue
        
        chosen_products = random.sample(available_products, min(num_items, len(available_products)))
        
        for product_supplier in chosen_products:
            po_items.append({
                "po_item_id": generate_id("poi"),
                "po_number": po["po_number"],
                "sku": product_supplier["sku"],
                "quantity": random.randint(10, 500),
                "unit_price": product_supplier["cost"]
            })
    
    return po_items

def generate_sales_orders(partners, warehouses, num_sos=20):
    sales_orders = []
    customers = [p for p in partners if p["partner_type"] == "CUSTOMER"]
    
    if not customers:
        return sales_orders
    
    statuses = ["DRAFT", "PENDING_APPROVAL", "APPROVED", "IN_TRANSIT", "DELIVERED", "CANCELLED"]
    
    # Calculate explicit date ranges
    now = datetime.now()
    six_months_ago = now - timedelta(days=180)
    three_weeks_ago = now - timedelta(days=21)
    
    for i in range(num_sos):
        # Creation date from 6 months ago to 3 weeks ago
        creation_date = fake.date_between(start_date=six_months_ago.date(), end_date=three_weeks_ago.date())
        # Ship date 1-4 weeks after creation
        ship_start = creation_date + timedelta(days=7)
        ship_end = creation_date + timedelta(days=28)
        ship_date = fake.date_between(start_date=ship_start, end_date=ship_end)
        
        sales_orders.append({
            "sales_order_id": generate_id("so"),  # Add surrogate ID for sanity checker
            "so_number": f"SO-{creation_date.year}-{i+1:04d}",  # Keep business key
            "customer_id": random.choice(customers)["partner_id"],
            "location_id": random.choice(warehouses)["location_id"],
            "status": random.choice(statuses),
            "creation_date": creation_date.isoformat(),
            "requested_ship_date": ship_date.isoformat()
        })
    
    return sales_orders

def generate_sales_order_items(sales_orders, products):
    so_items = []
    
    for so in sales_orders:
        # Each SO has 1-3 line items
        num_items = random.randint(1, 3)
        chosen_products = random.sample(products, min(num_items, len(products)))
        
        for product in chosen_products:
            markup_factor = random.uniform(1.2, 2.0)  # 20-100% markup
            so_items.append({
                "so_item_id": generate_id("soi"),
                "so_number": so["so_number"],
                "sku": product["sku"],
                "quantity": random.randint(5, 200),
                "unit_price": round(product["standard_cost"] * markup_factor, 2)
            })
    
    return so_items

def generate_shipments(partners, num_shipments=15):
    shipments = []
    logistics_providers = [p for p in partners if p["partner_type"] == "LOGISTICS_PROVIDER"]
    
    if not logistics_providers:
        return shipments
    
    transport_modes = ["AIR", "SEA", "LAND", "MULTIMODAL"]
    statuses = ["SCHEDULED", "IN_TRANSIT", "DELAYED", "CUSTOMS_HOLD", "DELIVERED"]
    
    # Calculate explicit date ranges
    now = datetime.now()
    six_months_ago = now - timedelta(days=180)
    one_week_ago = now - timedelta(days=7)
    
    for i in range(num_shipments):
        # Generate pickup date from 6 months to 1 week ago
        pickup_date = fake.date_between(start_date=six_months_ago.date(), end_date=one_week_ago.date())
        delivered_date = None
        status = random.choice(statuses)
        
        if status == "DELIVERED":
            # Delivered date is 1-14 days after pickup
            delivered_start = pickup_date + timedelta(days=1)
            delivered_end = pickup_date + timedelta(days=14)
            delivered_date = fake.date_between(start_date=delivered_start, end_date=delivered_end)
        
        shipments.append({
            "shipment_id": generate_id("ship"),
            "logistics_provider_id": random.choice(logistics_providers)["partner_id"],
            "tracking_number": f"TRK{fake.random_int(100000000, 999999999)}",
            "bol_number": f"BOL-{fake.year()}-{random.randint(10000, 99999)}",
            "transport_mode": random.choice(transport_modes),
            "status": status,
            "scheduled_pickup_date": pickup_date.isoformat(),
            "delivered_date": delivered_date.isoformat() if delivered_date else None
        })
    
    return shipments

def generate_shipment_items(shipments, sales_order_items):
    shipment_items = []
    
    if not sales_order_items:
        return shipment_items
    
    for shipment in shipments:
        # Each shipment contains 1-3 SO items
        num_items = random.randint(1, min(3, len(sales_order_items)))
        chosen_so_items = random.sample(sales_order_items, num_items)
        
        for so_item in chosen_so_items:
            # Ship partial or full quantity
            max_qty = so_item["quantity"]
            shipped_qty = random.randint(1, max_qty)
            
            shipment_items.append({
                "shipment_item_id": generate_id("shi"),
                "shipment_id": shipment["shipment_id"],
                "so_item_id": so_item["so_item_id"],
                "quantity_shipped": shipped_qty
            })
    
    return shipment_items

def generate_rmas(sales_orders, num_rmas=10):
    rmas = []
    
    if not sales_orders:
        return rmas
    
    reasons = ["DAMAGED_GOODS", "INCORRECT_PRODUCT", "QUALITY_ISSUE", "CUSTOMER_DISSATISFACTION"]
    statuses = ["REQUESTED", "APPROVED", "PROCESSED", "CLOSED"]
    
    for i in range(num_rmas):
        so = random.choice(sales_orders)
        # RMA created after the SO creation date
        so_creation = datetime.fromisoformat(so["creation_date"])
        now = datetime.now()
        creation_date = fake.date_between(start_date=so_creation.date(), end_date=now.date())
        
        rmas.append({
            "rma_id": generate_id("rma"),  # Add surrogate ID for sanity checker
            "rma_number": f"RMA-{creation_date.year}-{i+1:04d}",  # Keep business key
            "so_number": so["so_number"],
            "return_reason": random.choice(reasons),
            "status": random.choice(statuses),
            "creation_date": creation_date.isoformat()
        })
    
    return rmas

def generate_rma_items(rmas, sales_order_items, products):
    rma_items = []
    
    for rma in rmas:
        # Find items for this SO
        so_items = [soi for soi in sales_order_items if soi["so_number"] == rma["so_number"]]
        
        if not so_items:
            continue
        
        # Return 1-2 items from the original order
        num_items = random.randint(1, min(2, len(so_items)))
        chosen_items = random.sample(so_items, num_items)
        
        for so_item in chosen_items:
            return_qty = random.randint(1, so_item["quantity"])
            
            rma_items.append({
                "rma_item_id": generate_id("rmai"),
                "rma_number": rma["rma_number"],
                "sku": so_item["sku"],
                "quantity": return_qty,
                "condition": random.choice(["GOOD", "DAMAGED"])
            })
    
    return rma_items

def generate_compliance_records(partners, shipments, purchase_orders, rmas, num_records=8):
    compliance_records = []
    non_compliant_partners = [p for p in partners if random.random() < 0.3]  # 30% chance of issues
    
    categories = ["LATE_DELIVERY", "QUALITY_ISSUE", "DOCUMENTATION_ERROR", "COMMUNICATION_FAILURE"]
    statuses = ["OPEN", "UNDER_REVIEW", "RESOLVED"]
    
    # Calculate date range
    now = datetime.now()
    six_months_ago = now - timedelta(days=180)
    
    for i in range(min(num_records, len(non_compliant_partners))):
        partner = non_compliant_partners[i]
        incident_date = fake.date_between(start_date=six_months_ago.date(), end_date=now.date())
        
        compliance_records.append({
            "record_id": generate_id("nc"),
            "partner_id": partner["partner_id"],
            "category": random.choice(categories),
            "status": random.choice(statuses),
            "incident_date": incident_date.isoformat()
        })
    
    return compliance_records

def generate_evidences(compliance_records, shipments, purchase_orders, rmas):
    evidences = []
    
    for record in compliance_records:
        # Each compliance record has 1 piece of evidence
        evidence_type = random.choice(["shipment", "po", "rma"])
        
        evidence = {
            "evidence_id": generate_id("ev"),
            "record_id": record["record_id"],
            "shipment_id": None,
            "rma_number": None,
            "po_number": None
        }
        
        if evidence_type == "shipment" and shipments:
            evidence["shipment_id"] = random.choice(shipments)["shipment_id"]
        elif evidence_type == "po" and purchase_orders:
            evidence["po_number"] = random.choice(purchase_orders)["po_number"]
        elif evidence_type == "rma" and rmas:
            evidence["rma_number"] = random.choice(rmas)["rma_number"]
        
        evidences.append(evidence)
    
    return evidences

def generate_supporting_data(partners, products, warehouses, users):
    # Calculate date ranges
    now = datetime.now()
    six_months_ago = now - timedelta(days=180)
    one_month_ago = now - timedelta(days=30)
    
    # Approved Supplier List
    asl = []
    suppliers = [p for p in partners if p["partner_type"] == "SUPPLIER"]
    
    for product in products:
        for supplier in suppliers:
            if random.random() < 0.7:  # 70% of product-supplier combinations are approved
                approved_date = fake.date_time_between(start_date=six_months_ago, end_date=now)
                asl.append({
                    "asl_id": generate_id("asl"),
                    "sku": product["sku"],
                    "supplier_id": supplier["partner_id"],
                    "approved": True,
                    "approved_by": "user_0001",
                    "approved_at": approved_date.isoformat() + 'Z'
                })
    
    # Reorder Points
    reorder_points = []
    for warehouse in warehouses:
        for product in products:
            if random.random() < 0.6:  # 60% of products have reorder points set
                reorder_points.append({
                    "rp_id": generate_id("rp"),
                    "sku": product["sku"],
                    "location_id": warehouse["location_id"],
                    "reorder_point": random.randint(20, 200),
                    "reorder_quantity": random.randint(100, 1000)
                })
    
    # Supplier Terms
    supplier_terms = []
    suppliers = [p for p in partners if p["partner_type"] == "SUPPLIER"]
    
    for supplier in suppliers:
        supplier_terms.append({
            "terms_id": generate_id("st"),
            "supplier_id": supplier["partner_id"],
            "payment_terms": random.choice(["Net 30", "Net 60", "COD", "Prepay"]),
            "cancellation_fee_pct": round(random.uniform(0.0, 0.1), 3),
            "return_window_days": random.choice([15, 30, 60, 90]),
            "quality_guarantee": fake.boolean(chance_of_getting_true=80)
        })
    
    # Discrepancy Tickets
    discrepancy_tickets = []
    for i in range(5):
        created_date = fake.date_time_between(start_date=one_month_ago, end_date=now)
        discrepancy_tickets.append({
            "ticket_id": generate_id("dt"),
            "po_number": f"PO-2025-{random.randint(1, 25):04d}",
            "sku": random.choice(products)["sku"],
            "ordered_quantity": random.randint(100, 500),
            "received_quantity": random.randint(80, 120),
            "discrepancy_nature": random.choice(["SHORTAGE", "OVERAGE", "DAMAGED"]),
            "reported_by": "user_0002",
            "status": random.choice(["OPEN", "INVESTIGATING", "RESOLVED"]),
            "created_at": created_date.isoformat() + 'Z'
        })
    
    # Cancellation Reasons
    cancellation_reasons = [
        {
            "cancellation_reason_id": generate_id("cr"),  # Add surrogate ID for sanity checker
            "reason_code": "CHANGE_BUSINESS_REQ", 
            "description": "Change in Business Requirements"
        },
        {
            "cancellation_reason_id": generate_id("cr"),  # Add surrogate ID for sanity checker
            "reason_code": "SUPPLIER_NONCOMPLIANCE", 
            "description": "Supplier Non-Compliance"
        },
        {
            "cancellation_reason_id": generate_id("cr"),  # Add surrogate ID for sanity checker
            "reason_code": "DATA_ENTRY_ERROR", 
            "description": "Data Entry Error"
        },
        {
            "cancellation_reason_id": generate_id("cr"),  # Add surrogate ID for sanity checker
            "reason_code": "DUPLICATE_ORDER", 
            "description": "Duplicate Order"
        },
        {
            "cancellation_reason_id": generate_id("cr"),  # Add surrogate ID for sanity checker
            "reason_code": "MUTUAL_AGREEMENT", 
            "description": "Mutual Agreement"
        }
    ]
    
    return asl, reorder_points, supplier_terms, discrepancy_tickets, cancellation_reasons

def update_user_locations(users, warehouses):
    """Update user default locations to match actual warehouse IDs"""
    warehouse_ids = [w["location_id"] for w in warehouses]
    
    for user in users:
        user["default_location_id"] = random.choice(warehouse_ids)
    
    return users

def main():
    if not os.path.exists("data"):
        os.makedirs("data")
    
    print("Generating supply chain data...")
    
    # Generate core data
    print("Generating roles and users...")
    roles = generate_user_roles()
    users = generate_users(roles, 50)
    
    print("Generating partners...")
    partners = generate_partners(30)
    supplier_details, customer_details, logistics_details, warehouse_details = generate_partner_details(partners)
    
    print("Generating products...")
    products = generate_products(40)
    product_suppliers = generate_product_suppliers(products, partners)
    
    print("Generating warehouses...")
    warehouses = generate_warehouses(partners)
    
    # Update user locations now that warehouses are created
    users = update_user_locations(users, warehouses)
    
    print("Generating inventory...")
    inventory = generate_inventory(products, warehouses)
    
    print("Generating purchase orders...")
    purchase_orders = generate_purchase_orders(partners, warehouses, 25)
    purchase_order_items = generate_purchase_order_items(purchase_orders, product_suppliers)
    
    print("Generating sales orders...")
    sales_orders = generate_sales_orders(partners, warehouses, 20)
    sales_order_items = generate_sales_order_items(sales_orders, products)
    
    print("Generating shipments...")
    shipments = generate_shipments(partners, 15)
    shipment_items = generate_shipment_items(shipments, sales_order_items)
    
    print("Generating RMAs...")
    rmas = generate_rmas(sales_orders, 10)
    rma_items = generate_rma_items(rmas, sales_order_items, products)
    
    print("Generating compliance records...")
    compliance_records = generate_compliance_records(partners, shipments, purchase_orders, rmas, 8)
    evidences = generate_evidences(compliance_records, shipments, purchase_orders, rmas)
    
    print("Generating supporting data...")
    asl, reorder_points, supplier_terms, discrepancy_tickets, cancellation_reasons = generate_supporting_data(partners, products, warehouses, users)
    
    # Settings
    settings = {
        "default_currency": "USD",
        "po_approval_required": True,
        "automatic_reorder": False,
        "low_stock_threshold_pct": 0.15,
        "max_cancellation_days": 7,
        "rma_return_window_days": 30,
        "compliance_review_frequency_days": 90,
        "performance_rating_threshold": 4.0
    }
    
    # Prepare all data for saving
    all_data = {
        "user_roles": roles,
        "users": users,
        "partners": partners,
        "supplier_details": supplier_details,
        "customer_details": customer_details,
        "logistics_provider_details": logistics_details,
        "warehouse_partner_details": warehouse_details,
        "products": products,
        "product_suppliers": product_suppliers,
        "warehouses": warehouses,
        "inventory": inventory,
        "purchase_orders": purchase_orders,
        "purchase_order_items": purchase_order_items,
        "sales_orders": sales_orders,
        "sales_order_items": sales_order_items,
        "shipments": shipments,
        "shipment_items": shipment_items,
        "rmas": rmas,
        "rma_items": rma_items,
        "partner_non_compliance": compliance_records,
        "evidences": evidences,
        "approved_supplier_list": asl,
        "reorder_points": reorder_points,
        "supplier_terms": supplier_terms,
        "discrepancy_tickets": discrepancy_tickets,
        "cancellation_reasons": cancellation_reasons,
        "settings": settings
    }
    
    # Save each table to its own JSON file
    primary_key_map = {
        "user_roles": "role_id",
        "users": "user_id",
        "partners": "partner_id",
        "supplier_details": "partner_id",
        "customer_details": "partner_id",
        "logistics_provider_details": "partner_id",
        "warehouse_partner_details": "partner_id",
        "products": "product_id",  # Changed from sku to product_id
        "product_suppliers": "product_supplier_id",
        "warehouses": "location_id",
        "inventory": "inventory_id",
        "purchase_orders": "purchase_order_id",  # Changed from po_number to purchase_order_id
        "purchase_order_items": "po_item_id",
        "sales_orders": "sales_order_id",  # Changed from so_number to sales_order_id
        "sales_order_items": "so_item_id",
        "shipments": "shipment_id",
        "shipment_items": "shipment_item_id",
        "rmas": "rma_id",  # Changed from rma_number to rma_id
        "rma_items": "rma_item_id",
        "partner_non_compliance": "record_id",
        "evidences": "evidence_id",
        "approved_supplier_list": "asl_id",
        "reorder_points": "rp_id",
        "supplier_terms": "terms_id",
        "discrepancy_tickets": "ticket_id",
        "cancellation_reasons": "cancellation_reason_id",  # Changed from reason_code to cancellation_reason_id
        "settings": "settings_id"
    }
    
    for table_name, table_data in all_data.items():
        print(f"Saving {table_name}...")
        
        if table_name == "settings":
            # Settings should be saved as a single settings record with settings_id as key
            settings_record = table_data.copy()
            settings_record["settings_id"] = "global_settings"
            data_dict = {"global_settings": settings_record}
        elif isinstance(table_data, list) and table_data:
            # Convert list to dictionary keyed by primary key
            pk_col = primary_key_map.get(table_name)
            if not pk_col:
                print(f"Warning: No primary key defined for {table_name}")
                continue
                
            data_dict = {}
            for record in table_data:
                if pk_col in record:
                    data_dict[record[pk_col]] = record
                else:
                    print(f"Warning: Primary key '{pk_col}' not found in record for {table_name}")
        else:
            data_dict = {}
        
        filename = f"data/{table_name}.json"
        try:
            with open(filename, "w") as json_file:
                json.dump(data_dict, json_file, indent=2)
            print(f"Saved {len(data_dict) if isinstance(data_dict, dict) else 1} records to {filename}")
        except Exception as e:
            print(f"Error saving {filename}: {e}")
    
    print("Supply chain data generation complete!")
    print(f"Generated data for {len(all_data)} tables")

if __name__ == '__main__':
    main()