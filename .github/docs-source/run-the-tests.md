# Run the tests yourself

You need Git, Node.js 22.19 or later, and [OPA](https://www.openpolicyagent.org/docs/#1-download-opa), a small policy tool. OPA must be on your PATH. The two values below are for local tests only. They are not real keys.

```
opa version
```

## Get gateway v2.6.0

```
git clone --branch v2.6.0 https://github.com/context-stack-org/contextboundary-gw.git
cd contextboundary-gw
npm ci
```

## Set two test values

On Windows (PowerShell):

```
$env:TEST_AUDIT_SEAL_KEY = 'local-test-value'
$env:TEST_INTENT_ENVELOPE_BOOTSTRAP_KEY = 'local-owner-bootstrap-value'
```

On Mac or Linux:

```
export TEST_AUDIT_SEAL_KEY='local-test-value'
export TEST_INTENT_ENVELOPE_BOOTSTRAP_KEY='local-owner-bootstrap-value'
```

## Run the tests

Run these commands from the gateway checkout.

```
npm run test:conformance
npm run test:approvals
npm run test:subject-rules
npm run test:step-approvals
npm run test:interception
npm run test:receipts
npm run test:intent-envelope
npm run test:r4
npm run test:r6
npm run test:r8
npm run test:server-discover
```

| Suite | Coverage | Local execution |
| --- | --- | --- |
| `test:conformance` | 65 scenarios for the core rules and 18 optional scenarios for sequences of actions in one session | Two separate gateways on your computer |
| `test:session-rules` | Runs the scenarios for sequences of actions in one session on their own | Gateway on your computer |
| `test:step-approvals` | Checks approval of individual steps, who or what a job card allows, which targets the gateway remembers, what the approver sees, and how decisions are recorded and checked later | Local gateway and a stand-in tool server that records what it receives |
| `test:interception` | 93 assertions check which tools an agent can see, how calls and their replies are checked, and whether unsupported requests are blocked | Local gateway and a stand-in tool server that records what it receives |
| `test:receipts` | 10 assertions check that decision records link in order and can be verified with public keys | Node.js |
| `test:intent-envelope` | 28 assertions check that the written limits for a job stay fixed once the job starts | Gateway on your computer |
| `test:r4` | Checks when a result is changed or a step is held until it can proceed, and whether the gateway keeps count of the actions allowed for the job | Local gateway and a stand-in tool server that records what it receives |
| `test:r6` | 17 assertions check signed requests, key changes, repeated requests and verification with public keys | Gateway on your computer |
| `test:r8` | 10 assertions check that OpenTelemetry sends monitoring data | Node.js with a local program that collects the data |
| `test:server-discover` | 15 assertions check that the gateway answers discovery requests itself and uses the rules to decide what to show | Local gateway and a stand-in tool server that records what it receives |

The release lists 131 scenarios. The step approval suite also checks single-step approval, job card targets and remembered targets. See [How we test](/docs/how-we-test) for the release's counts and what they cover.
