QUALITY_REVIEW={"organ_id":"quality-review","name":"Quality Review","required_roles":["documentation","testing","security"],"required_capabilities":["repository_summarization","test_discovery","secret_pattern_scanning"],"integration_strategy":"role_grouped_report"}
SOFTWARE_DEVELOPMENT={"organ_id":"software-development","name":"Software Development","required_roles":["product","developer","testing","security"],"required_capabilities":["use_case_analysis","python_implementation","test_execution","secret_pattern_scanning"],"integration_strategy":"software_delivery_report"}
ORGANS={"quality-review": QUALITY_REVIEW, "software-development": SOFTWARE_DEVELOPMENT}
def known_organs(): return sorted(ORGANS)
