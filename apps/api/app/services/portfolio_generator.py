def build_portfolio_sections(parsed_data: dict) -> list[dict]:
    name = parsed_data.get("name") or "Portfolio Owner"
    summary = parsed_data.get("summary") or "I enjoy building software products that solve real problems."
    skills = parsed_data.get("skills") or ["Communication", "Problem Solving"]
    email = parsed_data.get("email")
    phone = parsed_data.get("phone")

    about_body = (
        f"Hi, I'm {name}. {summary} "
        "This portfolio was generated from my resume and can be edited section by section."
    )

    projects = [
        {
            "name": "Resume-to-Portfolio Platform",
            "description": "Built an end-to-end system to transform resume content into a publishable portfolio.",
            "stack": skills[:4],
        }
    ]

    contact = {"email": email, "phone": phone}

    return [
        {"section_type": "hero", "sort_order": 1, "content_json": {"title": name, "subtitle": summary}},
        {"section_type": "about", "sort_order": 2, "content_json": {"title": "About", "body": about_body}},
        {"section_type": "skills", "sort_order": 3, "content_json": {"title": "Skills", "items": skills}},
        {"section_type": "projects", "sort_order": 4, "content_json": {"title": "Projects", "items": projects}},
        {"section_type": "contact", "sort_order": 5, "content_json": {"title": "Contact", **contact}},
    ]
