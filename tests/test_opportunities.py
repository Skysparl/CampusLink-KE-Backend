from app.services.scraper import parse_opportunities_html
from tests.test_helpers import register_and_login


def test_create_filter_and_verify_opportunity(client, admin, auth_headers):
    _, campus_headers = register_and_login(
        client, "amina@students.jkuat.ac.ke", "Amina Wanjiku", "JKUAT"
    )
    _, gmail_headers = register_and_login(
        client, "kevin.kamau@gmail.com", "Kevin Kamau", "Strathmore"
    )

    # Nobody is verified just for their email domain
    auto_res = client.post(
        "/opportunities/",
        json={
            "title": "Software Engineering Industrial Attachment",
            "organization": "Safaricom PLC",
            "opportunity_type": "attachment",
            "location": "Nairobi",
            "application_url": "https://safaricom.co.ke",
            "deadline": "2026-12-31T23:59:59Z",
        },
        headers=campus_headers,
    )
    assert auto_res.status_code == 201
    assert auto_res.json()["is_verified"] is False

    # Unverified until an admin calls PATCH /verify
    unverified_res = client.post(
        "/opportunities/",
        json={
            "title": "Campus FinTech Hackathon",
            "organization": "Nairobi Tech Hub",
            "opportunity_type": "hackathon",
            "location": "Nairobi",
            "application_url": "https://example.co.ke",
            "deadline": "2026-12-20T23:59:59Z",
        },
        headers=gmail_headers,
    )
    assert unverified_res.status_code == 201
    opp_id = unverified_res.json()["id"]
    assert unverified_res.json()["is_verified"] is False

    # Filter verified_only=true
    verified_list = client.get("/opportunities/", params={"verified_only": True})
    assert verified_list.status_code == 200
    assert len(verified_list.json()) == 0

    # A normal student cannot verify
    assert client.patch(f"/opportunities/{opp_id}/verify", headers=campus_headers).status_code == 403

    # An admin can
    verify_res = client.patch(f"/opportunities/{opp_id}/verify", headers=auth_headers(admin))
    assert verify_res.status_code == 200
    assert verify_res.json()["is_verified"] is True


def test_scrape_is_admin_only(client):
    _, headers = register_and_login(
        client, "mercy@students.strathmore.ac.ke", "Mercy Njeri", "Strathmore"
    )
    assert client.post("/opportunities/scrape", headers=headers).status_code == 403


def test_scrape_endpoint_imports_and_deduplicates(client, admin, auth_headers):
    headers = auth_headers(admin)

    first_run = client.post("/opportunities/scrape", headers=headers)
    assert first_run.status_code == 200
    imported = first_run.json()
    assert len(imported) >= 3

    # Running scrape again returns existing items without creating duplicates
    second_run = client.post("/opportunities/scrape", headers=headers)
    assert second_run.status_code == 200
    all_opps = client.get("/opportunities/").json()
    assert len(all_opps) == len(imported)


def test_parse_opportunities_html_helper():
    sample_html = """
    <html>
      <body>
        <article class="opportunity-card">
          <h3 class="title">Cloud & DevOps Intern</h3>
          <span class="company">Kenya Airways</span>
          <span class="type">Internship</span>
          <span class="location">Nairobi</span>
          <a href="/careers/cloud-intern">Apply</a>
        </article>
      </body>
    </html>
    """
    parsed = parse_opportunities_html(sample_html, base_url="https://example.co.ke")
    assert len(parsed) == 1
    assert parsed[0]["title"] == "Cloud & DevOps Intern"
    assert parsed[0]["organization"] == "Kenya Airways"
    assert parsed[0]["application_url"] == "https://example.co.ke/careers/cloud-intern"


def test_opportunities_mock_mode(client, monkeypatch):
    monkeypatch.setenv("USE_MOCK_DATA", "true")
    res = client.get("/opportunities/", params={"verified_only": True})
    assert res.status_code == 200
    data = res.json()
    assert len(data) >= 1
    assert all(item["is_verified"] is True for item in data)

