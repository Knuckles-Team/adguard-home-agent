# CONN-ADGUARD-HOME-AGENT-CONNECTOR-CONTENT — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. Order is producer first.

- [x] T001 [US1] CONN-ADGUARD-HOME-AGENT-CONNECTOR-CONTENT-R001 Default content.
- [x] T002 [US1] CONN-ADGUARD-HOME-AGENT-CONNECTOR-CONTENT-R002 Pack extends only the core ontology.
- [ ] T003 [US1] CONN-ADGUARD-HOME-AGENT-CONNECTOR-CONTENT-R003.1 Regenerate the client and the served surface from the pinned upstream spec so the `global` group's `POST /version.json` is served; bound test `tests/test_surface_contracts.py::test_version_operation_is_served` (planned).
- [ ] T004 [US1] CONN-ADGUARD-HOME-AGENT-CONNECTOR-CONTENT-R003.2 Regenerate the client and the served surface from the pinned upstream spec so the `log` group's `PUT /querylog/config/update` is served and the POST/GET mismatch is reconciled; bound test `tests/test_surface_contracts.py::test_querylog_config_update_is_served` (planned).
- [ ] T005 [US1] CONN-ADGUARD-HOME-AGENT-CONNECTOR-CONTENT-R003.3 Regenerate the client and the served surface from the pinned upstream spec so the `safebrowsing` group's `PUT /safebrowsing` is served; bound test `tests/test_surface_contracts.py::test_safebrowsing_config_is_served` (planned).
- [ ] T006 [US1] CONN-ADGUARD-HOME-AGENT-CONNECTOR-CONTENT-R003.4 Regenerate the client and the served surface from the pinned upstream spec so the `parental` group's `PUT /parental` is served; bound test `tests/test_surface_contracts.py::test_parental_config_is_served` (planned).
- [ ] T007 [US1] CONN-ADGUARD-HOME-AGENT-CONNECTOR-CONTENT-R003.5 Regenerate the client and the served surface from the pinned upstream spec so the `rewrite` group's `PUT /rewrite/update` is served and the POST/PUT mismatch is reconciled; bound test `tests/test_surface_contracts.py::test_rewrite_update_is_served` (planned).
- [ ] T008 [US1] CONN-ADGUARD-HOME-AGENT-CONNECTOR-CONTENT-R003.6 Regenerate the client and the served surface from the pinned upstream spec so the `install` group's `GET /install/get_addresses`, `POST /install/check_config` and `POST /install/configure` are served; bound test `tests/test_surface_contracts.py::test_install_config_operations_are_served` (planned).
- [ ] T009 [US1] CONN-ADGUARD-HOME-AGENT-CONNECTOR-CONTENT-R004 Operator agent: explain what an AdGuard Home instance does and why.
- [ ] T010 [US1] CONN-ADGUARD-HOME-AGENT-CONNECTOR-CONTENT-R005 Administrator agent: apply and prove AdGuard Home configuration changes.
- [ ] T011 [US1] CONN-ADGUARD-HOME-AGENT-CONNECTOR-CONTENT-R006 The connector declares what it provides to the core.
- [ ] T012 [US1] CONN-ADGUARD-HOME-AGENT-CONNECTOR-CONTENT-R007 Every hand-written tool states its effect: read, write or destructive.
