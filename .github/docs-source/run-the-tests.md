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

The release lists 131 legacy conformance scenarios. The step approval suite also checks single-step approval, job card targets and remembered targets. See [How we test](/docs/how-we-test) for the release's counts and what they cover.
