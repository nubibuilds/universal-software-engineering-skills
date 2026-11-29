use crate::store::PaymentStore;
use thiserror::Error;

#[derive(Debug, Clone, PartialEq)]
pub struct Payment {
    pub id: u64,
    pub amount_cents: i64,
    pub refunded: bool,
}

#[derive(Debug, Error, PartialEq)]
pub enum RefundError {
    #[error("payment {0} not found")]
    NotFound(u64),
    #[error("payment {0} already refunded")]
    AlreadyRefunded(u64),
}

/// Refunds a payment in full.
pub fn refund(store: &mut dyn PaymentStore, id: u64) -> Result<i64, RefundError> {
    let mut payment = store.load(id).ok_or(RefundError::NotFound(id))?;
    if payment.refunded {
        return Err(RefundError::AlreadyRefunded(id));
    }
    payment.refunded = true;
    store.save(&payment);
    Ok(payment.amount_cents)
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::collections::HashMap;

    struct Mem(HashMap<u64, Payment>);
    impl PaymentStore for Mem {
        fn load(&self, id: u64) -> Option<Payment> { self.0.get(&id).cloned() }
        fn save(&mut self, p: &Payment) { self.0.insert(p.id, p.clone()); }
    }

    #[test]
    fn refunds_once() {
        let mut s = Mem(HashMap::from([(1, Payment { id: 1, amount_cents: 500, refunded: false })]));
        assert_eq!(refund(&mut s, 1), Ok(500));
        assert_eq!(refund(&mut s, 1), Err(RefundError::AlreadyRefunded(1)));
    }
}
