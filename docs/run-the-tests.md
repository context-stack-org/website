# Run the tests yourself

You need Git, Node.js 22.19 or later, and [OPA](https://www.openpolicyagent.org/docs/#1-download-opa), a small policy tool. OPA must be on your PATH. The two values below are for local tests only. They are not real keys.

```
opa version
```

## Get the gateway

```
git clone https://github.com/context-stack-org/contextboundary-gw.git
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

## Run the 131 tests

```
npm run test:conformance
npm run test:approvals
npm run test:subject-rules
```

| Command | Tests |
|---|---:|
| `test:conformance` | 83 |
| `test:approvals` | 18 |
| `test:subject-rules` | 30 |
