import frappe

@frappe.whitelist()
def entity_name(doc, method):
    health_care_entity = doc.get("health_care_entity")
    cluster = doc.get("cluster")

    if health_care_entity and cluster:
        doc.entity_id = f"{cluster}-{health_care_entity}"