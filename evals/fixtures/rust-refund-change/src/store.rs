use crate::refund::Payment;

/// Persistence boundary. Implemented over the `payments` table in production.
pub trait PaymentStore {
    fn load(&self, id: u64) -> Option<Payment>;
    fn save(&mut self, payment: &Payment);
}
