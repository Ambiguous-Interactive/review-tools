from pathlib import Path

import yaml


def test_dispatch_leaves_time_for_token_cleanup() -> None:
    source = Path(__file__).resolve().parents[1] / '.github/workflows/dispatch-coordinated-review.yml'
    workflow = yaml.load(source.read_text(encoding='utf-8'), Loader=yaml.BaseLoader)
    job = workflow['jobs']['dispatch']
    default = int(workflow['on']['workflow_call']['inputs']['timeout-minutes']['default'])
    assert job['timeout-minutes'] == '${{ inputs.timeout-minutes }}'
    steps = {step['id']: step for step in job['steps'] if 'id' in step}
    token = steps['dispatch-token']
    queue = steps['queue']
    assert token['uses'].startswith('actions/create-github-app-token@')
    assert token['with'].get('skip-token-revoke', 'false') == 'false'
    assert queue['if'] == "steps.dispatch-token.outcome == 'success'"
    assert token['continue-on-error'] == queue['continue-on-error'] == 'true'
    action_limit = int(token.get('timeout-minutes', 0))
    queue_limit = int(queue.get('timeout-minutes', 0))
    assert action_limit > 0 and queue_limit > 0
    # The runner applies the action timeout separately to creation and post-job revocation.
    assert 2 * action_limit + queue_limit < default
