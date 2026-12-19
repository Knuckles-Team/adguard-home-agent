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
