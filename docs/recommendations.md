# Alternative service recommendations

The existing Strands agent now has a complete **on-demand, read-only** path:
date-based cost ranking → before-credit threshold check → resource inventory and metrics → typed catalog rules → equivalent
workload cost comparison → recommendation report. The command-line runner uses the
same service. There is no migration, AWS write, schedule, email or SNS delivery.
The report itself is the on-demand notification. Live AWS validation remains a
separate deployment check; offline tests use fake clients only.

## AWS-first discovery and reusable workload answers

No new endpoints are needed. After cost analysis, the first request can be:

```json
{
  "analysis_id": "PASTE_CURRENT_ANALYSIS_ID",
  "service": "Amazon EC2",
  "regions": ["us-east-1"]
}
```

Available AWS inventory, configuration, metrics and target-service presence are
collected by the existing read-only collectors. If source resources are found but
there is not enough workload context, the result is `candidates_for_assessment`.
Its cards show catalog alternatives, automatic facts, scope and **only missing
owner questions**, with types and answer paths. This is initial discovery, not a
claim of compatibility, cost advantage or suitability. Failed collection, known
incompatibility, already-used targets and known no-cost-advantage outcomes are not
silently relabelled as valid recommendations. No source inventory means no
invented candidate resource. Raw measurement/collection gaps remain in details.

The main automatic sources remain Cost Explorer, service inventory/configuration,
existing CloudWatch metrics and AWS Price List when pricing prerequisites pass.
This update does not introduce exhaustive AWS-service searches, arbitrary S3 scans,
application-log collection, memory-agent installation or target deployment.

### Small owner-answer request

Use the resource ID returned by discovery and submit only what you know:

```json
{
  "analysis_id": "PASTE_CURRENT_ANALYSIS_ID",
  "service": "Amazon EC2",
  "regions": ["us-east-1"],
  "resource_id": "i-08228576b5fffc52a",
  "answers": {
    "trigger": "manual",
    "runs_per_month": {"min": 1, "max": 2},
    "purpose": "Count words in text files stored in S3"
  }
}
```

This owner-stated discrete-job plan can support investigating Lambda. It does
not fabricate a benchmark, event limit, target sizing or savings. An existing
measurement report is reused when available; an unmeasured job is labelled as
such. Evidence-based provisional suggestions still differ from fully validated
recommendations. When comparable costs pass existing checks, the current engine
selects the lowest validated target estimate for each workload; it never ranks
unpriced catalog candidates as cheapest.

Account and region are inferred only for an unambiguous configured/requested
scope. Narrow `account_id`/`regions` when multiple scopes are possible. Resource ID
is required unless a single saved/supplied resource identifies the target. This
prevents applying one owner's answer to unrelated resources. Canonical question
fields can also be supplied, e.g. `"workload.containerizable": true`. Scalar
application fields such as event_driven/lambda_invocation_type are supported.
Unknown answers may be omitted or null for supported nullable facts. Measurement,
pricing and collected-resource fields cannot be guessed through the simple-answer
interface. `requirements_assessed` is an explicit boolean confirmation, never a
default or inferred from free text. Existing advanced workload_inputs still work.

### Persistence and freshness

Supported answers, assessments and externally supplied reports are stored locally
in a bounded workload_profiles table alongside saved reports, after AWS inventory
has found the matching resource. Credentials and unsupported fields are not saved;
the existing redactor runs before persistence. Scoping includes configuration
fingerprint, canonical service, account, region and resource. TTL/size bounds reuse
the existing report-store settings (normally 24 hours and 1024 profiles). Cache
reads do not refresh retention; fresh owner updates can replace matching facts.
Every external measurement and prior evidence observation timestamp is retained.
Fresh submission timestamps describe new owner statements, not new measurements.

Later POSTs can omit workload_inputs/answers and reuse saved profiles while
refreshing the AWS inspection. The response's workload_profile shows reused and
submitted counts and retention_seconds. Fresh explicit answers override prior
answers, including a canonical null clearing a formerly known fact. Updating a
section does not re-date untouched compatibility evidence. Below-threshold calls
still skip inspection and do not save new answers. Saved GET reports remain
immutable snapshots and never run AWS collectors.

For an upgrade, recent same-scope saved recommendation snapshots can supply their
owner context and local measurement summaries. Recovery requires the original
context/report dates to remain within TTL; no derived approvals, prices or
simulation data are reconstructed. If no reusable facts exist, discovery asks only
what remains missing instead of pretending earlier external inputs were known.

Use examples/aws-first-recommendation-request.json and
examples/simple-workload-answers.json for the two stages. Keep EC2 stopped. Neither
stage changes AWS resources or creates Lambda. Savings remain unset until their
existing evidence and pricing prerequisites pass.

## Provisional suggestions from incomplete live evidence

`POST /recommendations` now distinguishes these outcomes:

- `recommended`: existing compatibility and qualifying cost/savings checks passed.
  `recommendation` (or multiple recommendations) retains its validated meaning.
- `provisional_suggestion`: positive workload facts support investigating at least
  one catalog alternative, but compatibility or pricing is incomplete. A single
  candidate appears in `suggestion`; multiple candidates appear in `suggestions`
  without claiming which is cheapest. `recommendation` remains null.
- `needs_information`: no supported provisional inference can be made yet.
  A catalog mapping alone does not justify a provisional or validated recommendation; it may identify a clearly labelled candidate for assessment.

Each provisional suggestion is labelled as a potential alternative, states the
actual supporting facts, and has null cost/savings fields. Questions are scoped
to that candidate, with evidence field names, types, units and allowed values.
Missing collected/planned/derived measurements are evidence_gaps, not requests
for users to guess CPU or memory. Requirements and pricing gaps stay explicit.
No existing compatibility or savings gate is relaxed and no additional AWS calls
or resource changes are introduced by this explanation layer.

For the real 1 MB word-count example, manual execution, the owner-stated 1–2
monthly-run plan and the actual scoped local test support investigating Lambda.
They do not establish complete-runtime performance or lower costs. Container
compatibility is not assumed, so Fargate is not automatically suggested from the
same facts. The explanation is deterministic and evidence-based, not a model
inventing a service, price or confidence score.

Existing live evidence can also support provisional container/database/network
candidates, and any catalog candidate that passed compatibility but lacks pricing
can be shown as provisional. Already-used, incompatible and no-cost-advantage
outcomes are not promoted; configuration errors, failed/partial collection and
expired-attestation reasons block this provisional path. Scope is preserved for
each resource/subject and suggestions across different workloads are not merged
into one supposed best choice.

Run a **new POST** with the same live request after updating/restarting FastAPI.
Saved GET reports remain immutable: older recommendation IDs will still show
their original results. New provisional reports retain their labels and gaps
when retrieved with GET. No new endpoint or simulation data is needed.

## Live workload connections (testing-cost_before_credits)

This branch has no simulation engine, $10 baseline or fixture price rates. The
runtime pricing service retrieves exact AWS Price List products, with SKU, rate,
effective date and retrieval timestamp. Defaults such as a 730-hour comparison
month, cache TTL, coverage criteria and AWS limits are settings/rules, not evidence
that this resource runs all month. Catalog support remains all five alternatives.

| Connection | Current implementation | Remaining input/evidence |
| --- | --- | --- |
| Billing and threshold | Cost Explorer before-credit snapshot and exact configured threshold | Refresh the saved analysis when expired |
| Inventory/target usage | Read-only AWS inventory in explicitly inspected accounts/regions | Permissions and complete coverage |
| CPU/instance memory | Existing CloudWatch/inventory collection | Representative coverage; memory utilization requires an existing metric |
| Application facts | New typed `application` fields converted to scoped dated attestations | Actual owner answers; unknowns stay unknown |
| Actual word-count report | New inline `measurement_report`, shown in POST/GET results | This local-only report is supporting context, not a complete benchmark |
| Baseline cost | Resource-attributed billing, or an explicitly assessed monthly projection | No automatic attribution of EC2 Compute + EC2 Other service totals |
| Alternative costs | AWS Price List query and equivalent-workload arithmetic | Assessed target sizing/duration, workload count and all dependent costs |
| Saved results | Existing POST/GET routes | No AWS changes or alternative deployment needed |

### Submit your actual test data

Restart FastAPI, then use `examples/live-word-count-request.json` with a current
analysis ID. It contains the actual reported 1 MB/186,813-word test measurements,
17.49 ms local processing, 24.73 MiB Python process peak RSS, and the owner-stated
manual 1–2 runs/month plan. Unknown compatibility facts are null. This is a
partial real-data request: **expect needs_information**, not guaranteed savings.
No role, instance or Lambda function is created by the recommendation API.

`application` accepts source/observed_at plus typed event_driven,
lambda_invocation_type, max_event_duration_seconds, max_request_payload_mb,
max_response_payload_mb and containerizable. Non-null values become evidence
records with the profile's account/region/resource. It also accepts contextual
trigger (manual/event/schedule/continuous), input_file_bytes, monthly_runs_min,
monthly_runs_max and requirements. Context does not silently approve requirements,
choose a workload count, or set workload_assessment to true. Do not submit the
same fact both in application and evidence. Free-text answers, simulated inputs
and unsupported flat fields now produce an explicit error instead of being ignored.
Existing structured evidence/pricing profiles continue to work.

The uploaded S3 JSON is **not automatically fetched**: paste its report into
measurement_report. The analyser does not need additional S3 read permissions for
this input path. The file's 1 MB size is not the Lambda invocation payload size;
a proposed invocation might instead carry a small S3 bucket/key reference. Manual
execution alone does not establish synchronous/asynchronous target invocation.
A single local processing measurement does not establish a maximum event duration,
instance-wide peak memory, representative coverage, or target billed duration.
No conversion is made from the Python RSS into instance memory utilization.

### Explicit monthly baseline for occasional workloads

Existing `pricing.current_cost` accepts `cost_basis`:

- `observed_period_normalized` (legacy default): resource-attributed observed cost
  is normalized by the observed calendar period and configured hours/month. Use
  only when that period has the same intended workload duty cycle; a short test
  session must not be presented as continuous monthly usage.
- `monthly_projection`: provide monthly_amount_usd and schedule_assessed: true,
  with dated scoped provenance in the same record. The amount must come from a
  resource-specific calculation/reconciled report that includes the assessed
  startup/run schedule, retained storage and other dependent/commitment costs.
  This value is **not defaulted or filled by the application**. Output labels it
  as a user-supplied projection, not an observed monthly bill.

Current public target prices are fetched only when compatibility and the existing
pricing assessments pass. No failed query is replaced with sample rates. A Lambda
benchmark/deployment is not automatically required by this update, but the existing
performance-equivalence assessment still needs evidence; local EC2 timings do not
establish it. Positive savings are based on exact Decimal values and exact_costs
are preserved in concise recommended results to avoid hiding sub-cent amounts.

Still needed for this test: representative full-runtime/maximum-task and memory
coverage, requirements assessment, an explicit target invocation/payload design,
assessed target duration/memory/architecture, a chosen monthly count or evaluated
range, resource monthly baseline, and dependent-cost/commitment assessments.
These gaps are real; the API will not fabricate them from the service bill.

## Testing branch: before-credit threshold gate

On `testing-cost_before_credits`, `POST /recommendations` checks the chosen service's
saved, exact before-credit cost against `cost_thresholds.services` before collecting
fresh workload evidence. `cost >= threshold` counts as reached. No billing request
is repeated during this check. The period is the saved analysis period, not a
monthly forecast. Credits and net cost remain visible separately.

Enable these settings in your existing **local** `agent/config.yaml` (merge with
its existing sections; keep your account/profile settings):

```yaml
alternatives:
  enabled: true
cost_thresholds:
  enabled: true
  currency: USD
  services:
    ec2: 0.01
    s3: 0.01
```

For your observed EC2 cost of $0.072418884 before credits, $0.01 crosses and $1.00
does not. You do not need to incur additional AWS charges for this test.

1. Restart FastAPI after editing the config.
2. Run `POST /cost-analysis` with the required dates.
3. Run `POST /recommendations` with the returned `analysis_id` and `service: "ec2"`.
4. See `threshold.status`: `below_threshold` skips evaluation; `threshold_reached`
   runs the existing compatibility and pricing checks. A reached threshold can
   still return `status: "needs_information"`; spending alone proves no alternative.
5. Retrieve the saved result with `GET /recommendations/{recommendation_id}`.
   This returns the original threshold decision, even after configuration changes.

Disabled, invalid or missing service thresholds block evaluation and report what
to configure. Old snapshots without verified before-credit data require a new
cost analysis. No candidate data is invented. No new endpoints, scheduled checks,
email or SNS alerts are added. The API response is the on-demand alert.

The CLI threshold recommendation flow (`agent.recommend` without an alternative
ID, and the hidden `/threshold-recommendations` route) also uses verified
before-credit costs. The separate legacy threshold-only agent tool retains its
existing net-cost semantics; direct `/alternatives/evaluate` remains an explicit
individual-candidate diagnostic that bypasses the spending gate.

## Test through FastAPI (browser interface)

FastAPI runs locally and calls the same read-only AWS recommendation service as
the CLI. You do not need to deploy it to AWS to test your AWS account.
Keep your working `agent/config.yaml` and existing AWS CLI profile.

From the project root in PowerShell:

```powershell
git pull --ff-only origin recomendation-added
.\.venv\Scripts\python.exe -m pip install fastapi uvicorn
$env:AWS_PROFILE = "cost-analyzer"
$env:COST_ANALYZER_API_KEY = (.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(32))")
$env:COST_ANALYZER_API_KEY | Set-Clipboard
.\.venv\Scripts\python.exe -m uvicorn agent.api:app --host 127.0.0.1 --port 8000
```

Leave that terminal running. Open **http://127.0.0.1:8000/docs** in your browser.
Click **Authorize** in Swagger and paste the key from your clipboard.
HTTP clients send the key in the `X-API-Key` header. Keep it private.

The API requires a key to create or read reports and run direct AWS evaluations.
It allows 10 AWS-capable POST requests per rolling minute per server process and
a maximum of 93 days per explicit cost query. Use one worker for local testing.
Multi-worker limits and per-user authorization require shared infrastructure.

Expand an endpoint, click **Try it out**, edit the request body and click **Execute**.

| Order | Endpoint | Purpose |
| --- | --- | --- |
| 1 | GET `/health` | Checks the API server only, without calling AWS |
| 2 | POST `/cost-analysis` | Runs cost analysis and returns `analysis_id` with a concise report |
| 3 | GET `/cost-analysis/{analysis_id}` | Views the saved cost report without new AWS calls |
| 4 | POST `/recommendations` | Evaluates and saves alternatives; returns `recommendation_id` |
| 5 | GET `/recommendations/{recommendation_id}` | Views that saved recommendation without reevaluation |

GET `/alternatives` is listed separately under **Supported alternatives**. The
older POST `/threshold-recommendations` and POST `/alternatives/evaluate` remain
functional for developer use but are hidden from Swagger/OpenAPI.

The four main POST/GET report routes use concise manager-facing responses by
default. Add the query parameter **`?include_details=true`** to inspect full evaluated
evidence and settings. This only changes the view, not the analysis or its ID.
GET routes do not create AWS sessions or call Cost Explorer, inventory, metrics,
pricing or the model; a new POST is required to refresh a result.

**Step 1 — POST `/cost-analysis`:**

```json
{
  "start_date": "2026-11-01",
  "end_date": "2026-11-13",
  "top_n": 5
}
```

The end date is **exclusive**, so this reads November 1–12. Omit both dates for
month-to-date; future end dates are rejected because this is actual spending, not
a forecast. The response includes `analysis_id`, three clearly labelled totals,
and only the requested `top_services` (up to `top_n`). Each service shows:

- `cost_before_credits_usd` — cost with only Credit records excluded.
- `credits_applied_usd` — actual signed credits (usually negative).
- `net_cost_usd` — the amount after those credits.

The report totals are `total_cost_before_credits_usd`,
`total_credits_applied_usd` and `total_net_cost_usd`. **Ranking uses cost before
credits**, so promotional credits do not hide expensive workloads. For example,
EC2 cost of $0.0244 and credits of -$0.0244 are displayed separately, with net $0.
This example is a reconciliation, not a forecast or a guaranteed amount for another period.

The Cost Explorer query groups by SERVICE and RECORD_TYPE in one paginated query,
using the same AmortizedCost metric. Refunds, discounts, Savings Plan negations,
fees and other non-Credit records retain their actual signs in before-credit cost.
It is not a reconstructed public list price or necessarily Usage-only spending.
Adding credits back to before-credit cost must reconcile exactly to net cost.
There is no duplicate full `services` list.
`service_count` is the total number found; `services_shown` is the number returned.
The complete list stays in the private snapshot for subsequent service selection.
EC2 Compute and EC2 - Other are grouped but
their source breakdown is available through `include_details=true`. Zero costs, credits and negative adjustments
are preserved. All billed regions are included in Cost Explorer's payer-level
totals; linked accounts may be included. Top-N does not restrict the overall total.
Unsupported currencies, malformed amounts and incomplete pagination block a
complete analysis instead of producing a misleading rank.

**Step 2 — POST `/recommendations`:**

```json
{
  "analysis_id": "PASTE_THE_ANALYSIS_ID_RETURNED_ABOVE",
  "service": "Amazon EC2",
  "regions": ["us-east-1"],
  "workload_inputs": []
}
```

Copy a returned service name; stable keys such as `ec2`, `rds`, `s3` are also accepted.
Omit `service` to choose the highest-cost service automatically. Each supported
candidate is evaluated with fresh evidence. The concise result includes the status,
reason, next action, and either required information or verified financial estimates.
A single preferred result appears in `recommendation`; multiple independent
resource results use `recommendations`. No cost threshold is required.
An unmapped service returns `no_supported_alternative`; nothing is invented for S3.

The POST response now includes **`recommendation_id`**. Copy it into GET
`/recommendations/{recommendation_id}` to see the same saved result. Copy the
cost POST's `analysis_id` into GET `/cost-analysis/{analysis_id}` in the same way.
Neither GET needs a request body. For example:

```text
GET /cost-analysis/analysis-YOUR_SAVED_ID
GET /recommendations/recommendation-YOUR_SAVED_ID
GET /recommendations/recommendation-YOUR_SAVED_ID?include_details=true
```

Default recommendation reports omit no-resource candidates, repeated settings,
raw rule codes and repeated evidence. Missing workload facts are deduplicated into
plain-language `required_information`. Collection failures, incomplete scope,
pricing assumptions and other decision-relevant limitations remain visible.
Full candidates, verdicts, sources and evaluated evidence are under `details` only
when explicitly requested. No missing fact or saving is invented to shorten a report.

Recommendations carry `selected_period_cost_before_credits_usd`,
`selected_period_credits_applied_usd` and `selected_period_net_cost_usd` from the saved
analysis, and default selection uses that analysis's before-credit ranking.
These are actual **service-level** amounts for the selected period.
It is never used as the monthly baseline for an individual resource. Monthly
estimates still require the verified resource-level costs/workload inputs below.
Fresh workload metrics have their own reported window; they are not claimed to
describe an arbitrary historical billing period.

GET does not rewrite old snapshots or invent a credit breakdown. A report created
before this change retains its original ranking and returns null for unknown
before-credit/credit amounts with `ranking_basis: net_cost_legacy`. Create a new
POST `/cost-analysis` to obtain the breakdown and use its new ID for recommendations.
Threshold/Strands cost tools keep their existing net-cost contracts; the new
before-credit ranking applies to this date-based API flow. Before-credit savings
opportunities are not a promise of reduced payable charges while credits cover usage.

Cost analyses and recommendations persist locally in `.cost_analyses.sqlite3` for
24 hours each (up to 1024 snapshots of each type), including across server restarts.
The database is Git-ignored. Recommendation snapshots contain sanitized evaluated
evidence; raw request bodies and AWS credentials are not saved. Each recommendation
POST creates a distinct ID; GET reads the historical result without rechecking AWS.
A recommendation can be retrieved for its own retention period even if its parent
analysis expires. Missing/deleted IDs
return HTTP 404, expired IDs HTTP 410, and changed account configuration HTTP 409.
Run the corresponding POST again to refresh. To change the local database location, set
`COST_ANALYZER_ANALYSIS_DB` on the server; HTTP callers cannot select its path.
Cost analysis does not require alternatives or thresholds to be enabled. Step 2
still requires `alternatives.enabled: true`.

For the separate optional **POST `/threshold-recommendations`** test, send:

```json
{"regions": ["us-east-1"], "workload_inputs": []}
```

To repeat an EC2-to-Lambda evidence check, send this to `/alternatives/evaluate`:

```json
{
  "alternative_id": "ec2-short-event-driven-to-lambda",
  "regions": ["us-east-1"],
  "workload_inputs": []
}
```

Other candidates use the IDs from GET `/alternatives`. The optional threshold request may
correctly return below-threshold spending; an alternative evaluation may correctly return
`needs_information`. FastAPI changes the interface, not the evidence requirements.
Use verified workload inputs below for complete compatibility and pricing.

The API reads configuration from `agent/config.yaml` by default. For another
local path set `COST_ANALYZER_CONFIG` before starting Uvicorn. HTTP requests cannot
select a configuration path or submit AWS credentials. Configuration is loaded
fresh per request. This interface is intended for your local loopback test;
external hosting/access controls are a separate deployment task.

## Enable and run the existing CLI

Keep your private `agent/config.yaml` and AWS authentication on your machine.
For a single-account local test using an existing AWS CLI profile, replace the
example `accounts` section with the following, using your actual 12-digit ID:

```yaml
accounts:
  - account_id: "YOUR_12_DIGIT_ACCOUNT_ID"
    account_type: payer
    region: us-east-1
    use_current_credentials: true
```

Omit `role_arn` and `external_id` in this explicit mode. Set `AWS_PROFILE` to your
existing profile. The session verifies `sts:GetCallerIdentity` matches the account
before reading account data. This does not grant permissions or create/modify IAM
roles. Cross-account configurations continue to use their existing role ARNs.

Merge these sections into your actual configuration (do not replace the accounts,
model or other existing configuration):

```yaml
alternatives:
  enabled: true
threshold_detection:
  enabled: true
cost_thresholds:
  enabled: true
  currency: USD
  services:
    ec2: 0.01
    s3: 0.01
alternative_decisions:
  min_coverage_pct: 80
  ec2_to_fargate:
    headroom_pct: 20
    sizing_statistic: max
  attestation:
    max_age_days: 30
  pricing:
    hours_per_month: 730
    currency: USD
  cache:
    ttl_seconds: 86400
```

The cent thresholds are for testing. Set appropriate production thresholds later.
Lambda → Fargate additionally needs your policy values for
`alternative_decisions.lambda_to_fargate.min_monthly_invocations`,
`min_average_concurrency` and `min_active_duty_cycle_pct`. These intentionally have
no invented defaults. Optional `pricing.min_monthly_savings_usd` and
`pricing.min_savings_pct` require savings to meet **both** configured minima.
Leaving savings minima unset still requires strictly positive savings.

From the project root in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m agent.recommend --config agent/config.yaml --request examples/recommendation-request.json
```

`examples/recommendation-request.json` checks month-to-date in `us-east-1`.
Omit `regions` to use each account's configured region. Only configured accounts
are inspected; omit `account_id` to inspect all of them. To select a period, give
both `start_date` and **exclusive** `end_date`, for example November 1 to November
13. Service spending is payer-level; it is never silently assigned to an instance.

An explicit alternative can be checked without reaching a threshold:

```json
{
  "alternative_id": "ec2-short-event-driven-to-lambda",
  "account_id": "YOUR_CONFIGURED_ACCOUNT_ID",
  "regions": ["us-east-1"],
  "resource_id": "YOUR_INSTANCE_ID",
  "workload_inputs": []
}
```

The Strands tools are `analyze_cost_recommendations` (threshold workflow) and
`evaluate_service_alternative` (explicit alternative). They register when
`alternatives.enabled` is true. The original evidence and threshold tools keep
their existing contracts. An earlier evidence-only prompt does not override the
new recommendation-tool instructions. The CLI and FastAPI interface call the same
recommendation service; neither starts the Bedrock agent runtime for these tests.

## Workload inputs

AWS cannot infer all application requirements. A missing statement, memory metric,
capacity benchmark, resource cost or exact price is reported as missing; it is
never replaced with a guessed passing value.

Each `workload_inputs` item selects **one** account, region and resource. Every
evidence record inside repeats that scope and includes:

```json
{
  "account_id": "YOUR_CONFIGURED_ACCOUNT_ID",
  "region": "us-east-1",
  "resource_id": "YOUR_RESOURCE_ID",
  "observed_at": "2026-11-13T00:00:00Z",
  "source": "Workload owner statement / benchmark report / CUR query reference",
  "value": true
}
```

For a complete input scaffold, copy
`examples/ec2-lambda-workload.example.json` to your private request file. Its
null values, placeholder dates and false confirmations intentionally block a
recommendation until you replace them with verified facts. For a different
CloudWatch memory schema, add a measured memory record as described below.

Dates must be timezone-aware and not in the future. Attestations expire according
to `attestation.max_age_days` when configured. Measurements must have been checked
within `cache.ttl_seconds` (default one day). An old measurement can be refreshed
only by checking its real source, not by changing a timestamp without verification.
Duplicate resource profiles and profiles outside the inspected scope are rejected.

Each profile needs `workload_assessment`, a record whose `value` is `true` only
after the owner has assessed **state, storage, networking, runtime/dependencies,
security and availability** requirements for the proposed alternative. This covers
application constraints the catalog/CloudWatch cannot establish. A benchmark is
still required for pricing equivalence; a passing catalog rule is not a production
migration guarantee. Use separate requests if alternative-specific assessments or
target architectures differ.

The profile's `evidence` maps the following keys to dated records:

| Alternative | Owner-supplied or measured input | Collected automatically |
| --- | --- | --- |
| EC2 → Lambda | `workload.event_driven`, `workload.lambda_invocation_type` (`synchronous`, `asynchronous`, `event_source_mapping`), `workload.max_event_duration_seconds`, `workload.max_request_payload_mb`, `workload.max_response_payload_mb` | Instance RAM; existing CWAgent peak memory when available |
| EC2 → ECS Fargate | `workload.containerizable` | Instance architecture/OS/vCPU/RAM, CPU peaks and memory measurement |
| Lambda → ECS Fargate | `workload.containerizable`, `workload.irreplaceable_lambda_behavior` (`absent`/`present`), `workload.trigger_replacement_assessed` | Invocation, duration and active-hour evidence; derived monthly invocation/concurrency/duty-cycle figures |
| RDS → Aurora Serverless v2 | `rds.aurora_version_mapping`, `rds.workload_capacity_estimate` | Exact source engine/version; regional `db.serverless` availability and engine-specific capacity bounds |
| NAT → gateway endpoints | `nat.s3.same_region_bytes`, `nat.s3.cross_region_bytes`, `nat.dynamodb.same_region_bytes`, `nat.dynamodb.cross_region_bytes` from deduplicated destination-attributed CUR/Flow Logs | Active NAT routes and active gateway endpoint prefix-list routes, per route table and destination service |

Default EC2 memory lookup uses an **existing** `CWAgent/mem_used_percent`, Maximum,
with exactly the `InstanceId` dimension. It never installs the CloudWatch agent.
For another schema or Windows memory metric, provide a measured
`ec2.memory_utilization_max_pct` record. Include:

```json
{
  "coverage": {"coverage_pct": 100, "window_days": 30},
  "collection_complete": true
}
```

Coverage is **raw** observed hours divided by expected hours across the entire
window, before zero filling. Standard metrics now emit this metadata too. Missing
counts are not treated as observations. Sparse Lambda metrics can therefore need
more evidence; the coverage policy is not automatically relaxed. Default minimum
history is 14 days and preferred collection window is 30 days.

The Aurora mapping record's `value` is:

```json
{
  "source_engine": "mysql",
  "source_version": "EXACT_SOURCE_VERSION",
  "target_engine": "aurora-mysql",
  "target_version": "EXACT_VERIFIED_TARGET_VERSION",
  "migration_assessed": true
}
```

For PostgreSQL use source `postgres`, target `aurora-postgresql`. The owner verifies
the migration mapping; the API checks regional target availability. The capacity
estimate value must contain `min_acu`, `average_acu`, `peak_acu`,
`features_assessed: true`, `performance_assessed: true`. All capacities must be in
order and within the **specific target version's** returned bounds. CPU alone is
never converted into ACUs. An API that does not return the needed bounds leaves
the result incomplete instead of using a universal ACU constant.

NAT traffic records also need `period_start`, `period_end_exclusive`,
`collection_complete: true` and a completed representative window. For pricing,
same-Region traffic must be **bidirectional and deduplicated**, with
`bidirectional: true` and `traffic_scope: "uncovered_route_tables"`. Count only
traffic still traversing the evaluated NAT from uncovered route tables. Do not
double-count ENIs or include traffic already using endpoints. Cross-Region and
non-S3/DynamoDB traffic cannot be offloaded by this mapping. S3 and DynamoDB
decisions are separate; a VPC endpoint flag alone does not prove route coverage.

## Cost inputs and equivalent workload

Each profile can contain a `pricing` record with the same scope, date and source.
The `value` member is not used for pricing; fields below live directly in the record.
Required confirmations are `workload_equivalent`, `performance_assessed`,
`overheads_assessed`, `commitments_assessed` (all true only after real assessment),
`currency: "USD"` and explicit `retained_monthly_cost_usd` (including zero).
Retained costs include commitments that continue after migration. Do not assume
public on-demand prices represent your current discounted bill.

Except for NAT's scoped processing estimate, supply `current_cost`, itself a
fresh dated scope/source record with `attribution: "resource"`, `currency: "USD"`,
`amount_usd`, `period_start`, `period_end_exclusive`. Use actual resource-attributed
CUR/reconciled billing, including relevant dependent costs. The code normalizes
this observed amount to the configured month length. Service totals from the
threshold alert are rejected as resource costs.

| Target | Additional pricing fields | Quantity calculation |
| --- | --- | --- |
| Lambda | `monthly_invocations`, `lambda_memory_mb`, `lambda_billed_duration_ms`, `target_architecture`, `architecture_assessed: true` | Requests; invocations × duration rounded up to milliseconds × configured GB |
| EC2 → Fargate | `target_os_family`, `target_architecture`, `monthly_billable_task_hours`, `task_billing_assessed: true` | Smallest valid CPU/RAM combination covering measured peaks plus configured headroom × task hours |
| Lambda → Fargate | Same Fargate fields plus benchmarked `target_peak_vcpu`, `target_peak_memory_mib` | Valid target task size from benchmark, not average Lambda concurrency treated as a capacity guarantee |
| Aurora | `aurora_node_count`, `aurora_storage_gb_month`, `aurora_io_mode` (`standard`/`io_optimized`), `io_mode_rates_assessed: true`; standard mode also `aurora_monthly_io_requests` | Average benchmarked ACUs × hours × nodes, storage, and applicable I/O |
| Gateway endpoints | Destination bytes above, `rates.nat_data_processing` | Eligible bytes normalized to month × NAT per-GB rate; documented gateway endpoint additional cost is zero |

Task hours must already include **number of tasks, image-pull/startup time and
per-task billing minima**. Qualify capacity with a workload benchmark that covers
peaks and availability. Large Linux Fargate sizes need
`platform_version_assessed: true`. Windows/ARM is rejected. Windows Fargate includes
a separate Windows license component. Multi-AZ RDS requires at least two assessed
Aurora nodes. Storage, backup, I/O, load balancers, queues, gateways, data transfer,
logs and other changed dependent costs must be included or explicitly assessed as
unchanged. Add changed costs using `additional_target_components`:

```json
{
  "name": "Assessed target dependent cost",
  "monthly_quantity": 100,
  "query": {
    "service_code": "AmazonEC2",
    "unit": "GB",
    "filters": {"usagetype": "EXACT_AWS_USAGE_TYPE"}
  }
}
```

For dependent services beyond the initial five, the price resolver accepts AWS
Price List service codes (including load balancers, queues, storage and logs).
No hand-entered unit rate is accepted. If a changed dependency cannot be priced by
the resolver, report insufficient data instead of omitting it.

### Exact rates

Standard target selectors are generated automatically from the evaluated service,
architecture, OS and billing mode. No price constants are embedded. Optional
`pricing.rates` overrides refine AWS Price List products; every rate query has
`service_code`, exact `unit`, and `filters` mapping AWS attribute names to exact
values. Region is always checked/injected by the resolver. Use existing billing
tools `describe_services`, `get_attribute_values`, `get_products` to inspect the
real SKU attributes rather than guessing names or selecting a cheapest SKU.
Overrides can specify the exact `usagetype` and other distinguishing attributes.
Protected usage-type suffixes still prevent selecting ARM for x86, a Windows
license as CPU infrastructure, or Aurora Serverless v1 instead of v2. Exact
selectors and units were checked against the public AWS regional catalog and
are covered by offline snapshot tests. The fixtures are price-format evidence,
not a live account validation or a substitute for fetching current prices.

| Rate key | Service | Unit | Required attributes / restrictions |
| --- | --- | --- | --- |
| `lambda_requests` | AWSLambda | Requests | `group`: AWS-Lambda-Requests or AWS-Lambda-Requests-ARM |
| `lambda_duration` | AWSLambda | Lambda-GB-Second | `group`: AWS-Lambda-Duration or AWS-Lambda-Duration-ARM |
| `fargate_cpu` | AmazonECS | hours | CPU usage-type suffix for Linux/x86, ARM or Windows |
| `fargate_memory` | AmazonECS | hours | Memory usage-type suffix; quantity is GB × task hours although AWS's unit string is hours |
| `fargate_windows_license` | AmazonECS | hours | Windows OS license usage type, separate from CPU infrastructure |
| `aurora_acu` | AmazonRDS | ACU-Hr | Target `databaseEngine`, exact mode-specific serverless SKU |
| `aurora_storage` | AmazonRDS | GB-Mo | Target engine/mode; standard MySQL uses AWS's shared `Any` engine SKU |
| `aurora_io` | AmazonRDS | IOs | Standard mode; MySQL uses the shared `Any` engine I/O SKU |
| `nat_data_processing` | AmazonEC2 | GB | `productFamily`: NAT Gateway, data processing usage type |

No match or multiple matches blocks pricing. Units must match exactly. Tiered
prices require a sourced `account_prior_units` value in the query for the same
aggregated billing usage class; the resolver integrates across contiguous tiers,
never selects the cheapest tier. Free-tier offsets, private discounts, taxes and
unmodelled rate conditions are not silently assumed. The response includes SKU,
rate codes, exact rates, effective/retrieval dates, quantities and assumptions.
Prices are cached per account, region and exact query with a bounded TTL.

## Outputs

| Status | Meaning |
| --- | --- |
| `recommended` | Compatible, equivalent-workload pricing complete and positive qualifying savings |
| `no_cost_advantage` | Compatible and priced, but not cheaper enough |
| `needs_information` | Missing/expired inputs, incomplete/denied collection, unset thresholds or pricing gaps |
| `incompatible` | A catalog incompatibility rule fired |
| `already_in_use` | Alternative already present in inspected scope or all NAT subject routes already covered |

Every decision has account/region/resource scope, matched rules or reasons, and
evidence sources. Inventory truncation and collection failures prevent a positive
recommendation. Presence is checked across **the listed regions only**, using
Lambda/ECS Fargate/Aurora inventory; uninspected regions are never claimed unused.
ECS Fargate is the target here; EKS Fargate presence is not inferred from ECS.

Reports are capped at 25 per alternative. Remaining resources are explicitly
unevaluated; request their `resource_id` individually. `preferred_recommendations`
chooses the lowest target monthly estimate among qualifying candidates for each
resource/subject. Never add savings for two competing replacements of one workload.
NAT savings exclude hourly gateway removal. S3 has no source-alternative mapping:
an S3 threshold breach correctly produces an alert without an invented replacement.

## Offline checks and your live validation

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m compileall -q agent shared tests
```

For live validation: enable flags, confirm the read permissions, run without
workload inputs first, inspect the returned gaps, then add only verified scoped
facts and pricing inputs. Check both cheaper and costlier results; remove a needed
fact and confirm `needs_information`. Verify actual threshold amounts, scope,
metrics, SKU rates and formulas against your AWS account. None of this requires
creating additional AWS resources.

AWS reference sources used by the implementation:

- [Price List GetProducts](https://docs.aws.amazon.com/aws-cost-management/latest/APIReference/API_pricing_GetProducts.html)
- [CloudWatch agent metrics](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/metrics-collected-by-CloudWatch-agent.html)
- [Aurora Serverless v2 requirements](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2.requirements.html)
- [RDS engine version API](https://docs.aws.amazon.com/AmazonRDS/latest/APIReference/API_DBEngineVersion.html)
- [Fargate pricing and billing duration](https://aws.amazon.com/fargate/pricing/)
- [Gateway endpoint pricing](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html)

## Concise provisional report

The default provisional response now shows the potential service, a short factual
reason, `savings_status: not_calculated`, null estimated savings, and grouped
`pending_checks`. IDs, the billing period, observed before-credit/credit/net costs,
resource scope and a compact threshold result remain visible. It does not repeat
raw measurement reports, technical field paths, every question, multiple null
cost fields, detailed limitations or repeated explanations. The validated-only
`recommendation` field is omitted from this provisional summary; `suggestion` (or
`suggestions` for multiple resources/candidates) is explicitly provisional.

Use `include_details=true` on the existing POST or saved GET route to see the
complete report under `details`: candidate-specific questions and input paths,
evidence gaps, supporting facts, exact threshold data and original measurements.
This is a presentation change; no measurements are upgraded, cost calculations
invented, compatibility gates relaxed or AWS operations added. Existing validated,
below-threshold, error and no-recommendation views keep their previous contracts.
