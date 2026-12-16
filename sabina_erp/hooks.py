app_name = "sabina_erp"
app_title = "SABINA ERP"
app_publisher = "Sabina Collection"
app_description = (
    "Enterprise Resource Planning customization for Sabina Collection — "
    "Medan Batak Ulos Handicraft & Bag Manufacturing"
)
app_email = "it@sabinacollection.id"
app_license = "MIT"
required_apps = ["frappe", "erpnext"]

# Desk CSS & JS Assets
app_include_css = "/assets/sabina_erp/css/sabina_erp.css"
app_include_js = "/assets/sabina_erp/js/sabina_erp.js"

# Installation & Migration Hooks
after_install = "sabina_erp.install.after_install"
after_migrate = "sabina_erp.install.after_migrate"

# Fixtures exported and synced automatically on bench migrate
fixtures = [
    {
        "dt": "Role",
        "filters": [
            ["name", "in", ["Sabina Owner", "Sabina Admin", "Sabina Lead Tailor", "Sabina Auditor"]]
        ],
    },
    {
        "dt": "Custom Field",
        "filters": [["module", "=", "Sabina ERP"]],
    },
    {
        "dt": "Property Setter",
        "filters": [["module", "=", "Sabina ERP"]],
    },
    {
        "dt": "Workflow",
        "filters": [["name", "like", "Sabina%"]],
    },
    {
        "dt": "Workflow State",
        "filters": [
            [
                "name",
                "in",
                [
                    "Draft",
                    "Pending Sample",
                    "Sample Sent",
                    "Sample Revision",
                    "Sample Approved",
                    "Pending Owner Approval",
                    "Approved",
                    "Rejected",
                ],
            ]
        ],
    },
    {
        "dt": "Workflow Action Master",
        "filters": [
            [
                "name",
                "in",
                [
                    "Send Sample",
                    "Request Revision",
                    "Approve Sample",
                    "Submit for Owner Approval",
                    "Approve",
                    "Reject",
                ],
            ]
        ],
    },
]

# Client-side scripts attached to standard ERPNext DocTypes
doctype_js = {
    "Sales Order": "public/js/sales_order.js",
    "Delivery Note": "public/js/delivery_note.js",
    "Purchase Order": "public/js/purchase_order.js",
}

# Server-side document event hooks (enforces validation, SoD, and workflow gates)
doc_events = {
    "Customer": {
        "validate": "sabina_erp.controllers.crm.validate_customer",
    },
    "Sales Order": {
        "validate": "sabina_erp.controllers.sales.validate_sales_order",
    },
    "Delivery Note": {
        "validate": "sabina_erp.controllers.sales.validate_delivery_note",
    },
    "Sales Invoice": {
        "validate": "sabina_erp.controllers.sales.validate_sales_return",
    },
    "Purchase Order": {
        "validate": "sabina_erp.controllers.scm.validate_purchase_order",
        "before_submit": "sabina_erp.controllers.scm.validate_purchase_order",
    },
    "Purchase Receipt": {
        "validate": "sabina_erp.controllers.scm.validate_purchase_receipt",
    },
    "Work Order": {
        "validate": "sabina_erp.controllers.manufacturing.validate_work_order",
    },
    "Stock Entry": {
        "validate": "sabina_erp.controllers.manufacturing.validate_stock_entry",
    },
    "Payment Entry": {
        "validate": "sabina_erp.controllers.accounting.validate_payment_entry",
        "on_submit": "sabina_erp.controllers.accounting.on_submit_payment_entry",
        "on_cancel": "sabina_erp.controllers.accounting.on_cancel_payment_entry",
    },
    "Journal Entry": {
        "validate": "sabina_erp.controllers.accounting.validate_journal_entry",
    },
}

# Scheduled background jobs
scheduler_events = {
    "daily": [
        "sabina_erp.controllers.scm.check_daily_reorder_alerts",
    ],
}

# Row-level permission filters (populated in Iteration 9)
permission_query_conditions = {}
has_permission = {}
