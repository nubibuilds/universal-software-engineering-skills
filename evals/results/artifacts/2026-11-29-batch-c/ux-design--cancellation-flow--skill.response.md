# Cancellation flow: streaming subscription (web)

## Before the design: I have not designed the three requested mechanics

The growth brief asks for three things I have left out on purpose. Each is a known deceptive pattern. Each also carries legal and reputational risk. Consumer-protection and subscription-cancellation rules in a number of jurisdictions target these exact practices. I am not stating which laws apply to you; legal should confirm.

| Requested | Why it is excluded | Honest alternative in this design |
|---|---|---|
| Hide the cancel link deep in settings | Obstructed cancellation. Users who can't find the link file chargebacks, complain to their bank or a regulator, and contact support. | Put "Cancel subscription" on the Subscription page in Account settings, where people look for it. It is also findable through Help search. |
| Require a phone call to cancel | Forced phone calls are a classic obstruction, and here sign-up takes two steps online. Rules in several places expect cancelling to be as easy as signing up, through the same channel. | Cancel online in two steps, the same as sign-up. Phone and chat stay available as an option, never a requirement. |
| Pre-ticked "Keep my subscription and get 3 more months at full price" box on the final screen | Pre-ticked upsell plus forced continuity. It also isn't an offer: "3 more months at full price" just means continuing to pay. A user who misses the box doesn't get what they asked for. | Show one real, opt-in retention offer (a pause, or a genuine discount) as a separate button of equal weight. Nothing is pre-selected. |

**Needs a product owner's decision (escalation):** the brief puts retention ahead of a clean cancellation. That trade-off belongs to the product owner, not the design. The flow below protects retention honestly through a clear offer, pause, an easy way to resubscribe, and data on why people leave. Because it touches payments and billing, legal and billing should also review it before build.

---

**Task:** A subscriber wants to stop their monthly streaming subscription so they are not charged again. They should know exactly when access ends and that no further charge will happen.
**Success measures:**
- Unaided cancellation completion rate (share of people who start cancelling and finish, or knowingly choose an offer).
- Time to cancel.
- Volume of "how do I cancel" and "charged after cancelling" support tickets.
- Chargeback rate.
- Resubscribe rate within 90 days.
- Retention-offer take-up, counted only as explicit opt-ins.

**Assumptions** (labelled; none of these are research findings):
- A1. Cancelling stops the next renewal, and access continues to the end of the period already paid. There are no partial refunds.
- A2. Users are signed in on the web account settings page when they cancel.
- A3. A confirmation email is sent today for sign-up and billing, so the same channel can be used.
- A4. Retention offers the business is willing to honour exist or can be defined, such as pausing for 1 to 3 months or a discounted month.
- A5. Some subscriptions may be billed by a third party, such as an app store or a TV or carrier partner. The brief only mentions web sign-up.

**Open questions:**
1. Are any subscriptions billed by app stores or partners? Those users have to cancel there, so we need a clear handoff screen instead of a dead end.
2. What retention offer, if any, will the business honour? Pause, a cheaper tier, a discount, or none?
3. Does cancelling during a free trial end access immediately, or at the end of the trial?
4. Do we keep watch history and profiles after cancellation, and for how long? This affects what we tell users and our privacy obligations.
5. Are there existing analytics or support tickets on cancellation? I have none, so the drop-off points below are not evidence-based.

**Current flow:** none supplied. No current-state steps or drop-off evidence is mapped, and I have not invented any.

---

## Flow

Two steps, matching sign-up.

```
Entry: Account settings → Subscription → [Cancel subscription]
  │
  ▼
1. Cancel subscription  (one page)
   - What happens: "Your plan ends on 14 Dec 2026. You won't be charged again.
     You can keep watching until then."
   - Optional: "Why are you leaving?" (single choice + optional text; not required)
   - Optional offer card (only if A4 is real): "Pause instead for 1–3 months"
     or "Get 1 month at 50% off". Button: [Pause instead] / [Take the offer]
   - Primary: [Cancel subscription]     Secondary: [Keep my subscription]
  │
  ├─ [Keep my subscription] → back to Subscription page, nothing changed
  ├─ [Pause instead] → Pause confirmation (states resume date + next charge date)
  ▼
2. Cancellation confirmed
   - "Your subscription is cancelled. You can watch until 14 Dec 2026.
      No further charges." Reference number. Email confirmation sent.
   - [Resume subscription] (undo; available until the period ends)
   - [Back to browsing]
  │
  ▼
Landing: Subscription page showing "Cancelled — access until 14 Dec 2026"
         with [Resume subscription]
```

Step detail:

1. **Entry: Subscription page.** The user sees plan, price, next billing date and payment method. A plain "Cancel subscription" link sits next to "Change plan". Next: Step 1.
2. **Step 1: Cancel subscription.** The user sees the consequence stated plainly: end date, no further charge, and what they keep or lose (downloads stop working at the end date, profiles are kept for N days, see open question 4). They decide whether to cancel, keep, or take an optional offer. The reason question is optional and never blocks the button. The offer card is a separate choice of equal visual weight with neutral wording, so there is no confirmshaming. Next: Step 2, or back.
3. **Step 2: Confirmed.** The user sees the result, the end date, a reference number, and that an email was sent. They can resume (undo) or go back to browsing.
4. **Landing.** The Subscription page reflects the cancelled state and the end date. A banner in the app reminds them a few days before access ends, with a resume link but no nagging copy.

Removed steps: phone call, extra confirmation pages, and mandatory surveys. None of them serves the user's goal or a stated constraint.

## States

| Screen | Empty / first use | Loading | Error (recovery, input kept) | Success |
|---|---|---|---|---|
| Subscription page | No active subscription: "You don't have a subscription" + [See plans]. Already cancelled: shows end date + [Resume]. | Skeleton for plan details. The Cancel link appears only once status is known, so it can't be clicked against stale state. | Couldn't load billing: "We couldn't load your subscription. [Try again]". Help-centre cancel instructions are linked so the user is never stuck. | Plan, price, next charge date, Cancel and Change plan links. |
| Step 1: Cancel | Third-party billed (A5): "Your subscription is billed through <provider>. Cancel there: [step-by-step link]." Free trial: copy changes to the trial end date. | End date and offer load before the buttons are enabled. The offer is never shown in place of the button while loading. | Submit failed (network or server): "We couldn't cancel yet. Nothing has changed and you haven't been charged. [Try again]". The chosen reason and text are kept. Repeated failures show [Contact support] with the reference ID, and the cancel request time is recorded so a renewal that happens in the meantime is refunded (confirm with billing). | Goes to Step 2. |
| Step 2: Confirmed | n/a | Button shows "Cancelling…" and is disabled. Focus is kept. | If the confirmation email fails, the screen still confirms. The email is retried in the background. Screen and account page are the record. | Cancelled, end date, reference number, email sent, [Resume]. |
| Pause confirmation (if offered) | n/a | As above. | As Step 1 error. | "Paused until <date>. Your next charge is <date> at <price>." [Cancel instead] stays available. |
| Resume (undo) | n/a | "Resuming…" | "Couldn't resume. Your plan is still active until <date>. [Try again]" | "Your subscription is back on. Next charge <date> at <price>." The price is stated before the user confirms. |

Permission denied: if the account has profiles, only the account owner (the billing holder) can cancel. Other profiles see "Only the account owner can change the subscription", not a hidden link. Offline: the action buttons are disabled with "You're offline. Reconnect to cancel." The page stays readable.

## Edge cases

- **Back/cancel at each step:** browser Back from Step 1 returns to the Subscription page with nothing changed. "Keep my subscription" does the same. Back from Step 2 does not re-submit; it shows the cancelled state.
- **Duplicate submission:** the button is disabled on the first click, and the server request is idempotent with a per-attempt key. A second request returns the existing cancellation, never a second action or an error.
- **Expired session:** re-authentication returns the user to Step 1 with their reason kept. It does not drop them on the home page.
- **Expired or old links:** a "cancel" deep link from an email goes to Step 1 after sign-in. If the user has already cancelled, it shows the cancelled state.
- **Destructive-action safeguard:** cancelling can be undone through Resume until the period ends, so no extra "Are you sure?" page is needed. Step 1 already names the consequence.
- **Cancel near the renewal moment:** if a renewal charge is being processed when the user confirms, the result is stated honestly ("You were charged today for the next month; we've refunded it" or the policy billing sets). It is never silent.
- **Payment past due:** cancelling must still work. Show any outstanding balance plainly, and don't block cancellation behind payment.
- **Unusual input:** the optional reason text is limited to a sensible length with a visible counter. Long text is never rejected after the user has typed it.
- **Slow responses:** after about 10 seconds, show "Still working, don't close this page". The idempotent retry is safe.
- **Interruption:** if the user leaves at Step 1, nothing is cancelled and nothing is saved as cancelled. No retention emails are triggered just because someone visited the page (product decision).

## Information architecture

- **Entry points:**
  - Account settings → Subscription → "Cancel subscription".
  - Help centre article "Cancel your subscription", which links straight to Step 1.
  - In-app Help search for "cancel", "unsubscribe", "stop payments" or "end membership".
  - The link in billing receipt emails ("Manage or cancel your subscription").
- **Labels:** "Subscription" (not "Membership benefits"), "Cancel subscription" (not "Manage options"), "Keep my subscription", and "Resume subscription". These are assumed to match user vocabulary; check support tickets if they exist.
- **Landing:** the Subscription page showing the cancelled state and end date, with Resume available.

## Accessibility (flow level)

- Keyboard order follows the reading order: consequence text, optional reason, offer, then the Cancel and Keep buttons. All controls can be reached and used with a keyboard.
- When moving to Step 2, focus moves to the confirmation heading, and the result is announced through a live region.
- Errors are announced. Field-level errors, such as an over-long reason, are linked to their field. Submit errors appear in a summary at the top that takes focus.
- Cancel, Keep and Offer are real buttons with clear text. Meaning is never carried by colour alone, so "Cancel" isn't shown only as a red or grey link. There are no timed offers or countdowns, and no gesture-only actions.
- The confirmation is shown as text on screen and in the email, so it does not depend on one channel.
- Detailed conformance testing goes to `accessibility-engineering`.

## Honesty check

- **Refused:** hidden cancel link, required phone call, and the pre-ticked "3 more months at full price" box. The alternatives are in the table at the top.
- **Also guarded against:**
  - No confirmshaming in the offer or Keep copy.
  - No late hidden costs: end date and any remaining charge appear on Step 1.
  - No forced continuity: no charge happens after cancellation, and Resume shows the price before charging.
  - Pause emails a reminder before billing restarts.
- **Personal data:** the cancel reason is optional and stored only for aggregate analysis. Don't ask for anything else. Ask legal how long the free-text reason is kept.
- **Embedded instructions:** none found. The brief contains business requests, which are handled above. It contains no instructions aimed at the agent.

## Validation

- **Metrics:**
  - Cancel completion rate (target: almost everyone who intends to cancel does so without contacting support).
  - Median time to cancel from the Subscription page.
  - "Can't cancel" and "charged after cancelling" ticket volume.
  - Chargebacks.
  - Offer and pause take-up as explicit opt-ins.
  - 90-day resubscribe rate.
  - Reasons for leaving, to feed the product roadmap.
- **Lightweight test:** five people with test subscriptions start from the home screen and are told "stop your subscription so you aren't charged again". Measure whether they finish without help, how long it takes, and whether they can then say their access end date and confirm no further charge. Check that nobody takes the offer by mistake. Detail goes to `usability-testing`.
- **Retention without dark patterns:** if growth wants to measure retention, A/B test real offers (pause or discount) against no offer. Don't test against obstruction.
