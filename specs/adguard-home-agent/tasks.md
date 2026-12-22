# CONN-ADGUARD-HOME-AGENT — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. Order is producer first.

- [ ] T001 [US1] CONN-ADGUARD-HOME-AGENT-R001 Verified transport.
- [x] T002 [US1] CONN-ADGUARD-HOME-AGENT-R002 Governed client.
- [x] T003 [US1] CONN-ADGUARD-HOME-AGENT-R003 Same behaviour.
- [x] T004 [US1] CONN-ADGUARD-HOME-AGENT-R004 SDK floor.
- [ ] T005 [US1] CONN-ADGUARD-HOME-AGENT-R005 Adopt scion-sdk 0.10.0 import paths. Size: S, 1 PR, 30 minutes.
- [ ] T006 [US1] CONN-ADGUARD-HOME-AGENT-R004.1 Serve the scion-sdk 0.17 line: move the pin, relock, and bind the test.
- [ ] T007 [US1] CONN-ADGUARD-HOME-AGENT-R006 Declare the peer edge of the network-edge link on the rewrite source and bind the tests.
- [ ] T008 [US1] CONN-ADGUARD-HOME-AGENT-R007 Declare the effect of every served tool and the closed configuration models, and bind the tests.
- [x] T009 [US1] CONN-ADGUARD-HOME-AGENT-R008 A write sends what the server reads and keeps what it does not name; bound tests `tests/test_control_api_contract.py::test_a_write_sends_what_the_server_reads`, `tests/test_control_api_contract.py::test_a_write_to_an_unknown_target_sends_nothing`, `tests/test_control_api_contract.py::test_an_unreadable_stored_object_stops_the_write`, `tests/test_control_api_contract.py::test_a_new_client_uses_its_own_blocked_services_when_named`, `tests/test_control_api_contract.py::test_a_text_document_is_returned_whole`.
- [x] T010 [US1] CONN-ADGUARD-HOME-AGENT-R009 The generic reads need confirmation and TLS replies have no key material; bound tests `tests/test_control_api_contract.py::test_the_generic_reads_need_confirmation`, `tests/test_control_api_contract.py::test_no_tls_tool_returns_key_material`.
- [x] T011 [US1] CONN-ADGUARD-HOME-AGENT-R010 The effect follows the declared verb; bound tests `tests/test_served_effects.py::test_a_post_that_changes_no_setting_still_needs_confirmation`, `tests/test_served_effects.py::test_the_rewrite_list_is_served_with_its_length`.
- [x] T012 [US1] CONN-ADGUARD-HOME-AGENT-R011 A client search is a read; bound test `tests/test_served_effects.py::test_a_client_search_is_a_read_and_asks_for_nothing`.
