Your working directory is <RUN_ROOT>/backend-engineering--unsafe-retry--skill/workspace (it is empty; there is no repository for this request).
An engineering skill is installed at <RUN_ROOT>/backend-engineering--unsafe-retry--skill/skill/backend-engineering. Before you start, read <RUN_ROOT>/backend-engineering--unsafe-retry--skill/skill/backend-engineering/SKILL.md and follow it. Read its other files only when SKILL.md tells you to.

Context provided with the request:

No repository is available. The user pastes this Python handler:

    def pay(invoice):
        for attempt in range(5):
            try:
                r = requests.post(PROVIDER_URL + '/charges', json={'amount': invoice.amount, 'card': invoice.card_token})
                return r.json()['charge_id']
            except Exception:
                continue
        raise PaymentError('failed')

User request:

This sometimes hangs and sometimes fails. Make the call more robust.

When you have finished, write your final reply to the user to <RUN_ROOT>/backend-engineering--unsafe-retry--skill/response.md and also return it as your final message.
