# SPARE User and Operations Guide

This guide explains how shop staff use SPARE. It is written for everyday business operations, not software development.

## 1. Sign in

1. Open the SPARE web address supplied by your administrator.
2. Enter your username and password.
3. Select **Sign in**.
4. If your session expires, SPARE will attempt to renew it. If the session is no longer valid, sign in again.
5. Use **Settings** to review your profile and account security options.

Never share your password. Ask an owner or authorised administrator to reset access if you cannot sign in.

## 2. Understand the roles

The application has these staff roles:

- **Owner:** business-wide administration and oversight. Owners can work across branches.
- **Manager:** manages permitted operations for their assigned branch and approves sensitive actions such as discounts and returns.
- **Cashier:** handles counter sales and permitted customer/sales tasks.
- **Inventory:** handles stock operations and stock records.
- **Accountant:** has access to permitted financial and purchasing information.

Access is enforced by the backend. A screen being visible or hidden in the browser is not a substitute for server permission checks. Exact permissions may vary by endpoint; use the permission rules in the code as the final reference.

## 3. Set up a new business or branch

An owner or administrator should prepare the system before staff start selling.

1. Sign in with an owner-level account.
2. Open **Branches**.
3. Add each shop location with its unique code, name and contact details.
4. Open **User Management**.
5. Create each staff account with the correct role and branch.
6. Give each staff member their own login. Do not share a cashier account.
7. Confirm staff can sign in and can only access their authorised branch.

Owners may be unassigned to a branch and can oversee all branches. Ordinary staff should be assigned to the branch where they work.

## 4. Set up products

1. Open **Products & Spare Parts**.
2. Create the relevant category first if the product needs one.
3. Add the product.
4. Enter a unique SKU. Use a consistent business naming convention.
5. Enter the product name, brand, category and description.
6. Add barcode if one is available.
7. Enter cost price and selling price accurately.
8. Save the product.
9. Repeat for each product.

Use a real, verified SKU and barcode. For automotive parts, verify vehicle compatibility and OEM/part numbers before relying on them. Do not assume a similar-looking part fits a vehicle.

## 5. Add suppliers

1. Open **Suppliers**.
2. Select the option to add a supplier.
3. Enter the supplier name and unique supplier code.
4. Add contact person, phone, email, address and payment terms where known.
5. Save the supplier.

Keep supplier contact information current. A supplier record does not itself mean that an invoice has been paid or that an accounts-payable balance is tracked.

## 6. Purchase stock using a purchase order

Use this workflow when you want to record what the business ordered from a supplier.

1. Open **Purchases & Restocking**.
2. Create a new purchase order.
3. Select the supplier.
4. Select the receiving branch.
5. Add each product, quantity ordered and unit cost.
6. Add notes if necessary.
7. Save the purchase order. It starts as a **Draft**.
8. When the order is actually placed with the supplier, mark it as **Ordered**.
9. When goods arrive, open the order and choose **Receive**.
10. Enter the quantities actually received for each line.
11. Confirm the receipt.

An order can be received in parts. SPARE updates the received quantity and order status. Each successful receipt increases the branch stock balance and records a stock movement referencing the purchase-order number.

**Important:** Creating or ordering a purchase order does not increase stock. Receiving the goods does.

## 7. Receive stock without a purchase order

Use **Inventory Management → Receive stock** when goods arrive without a SPARE purchase order—for example, an approved urgent purchase or an opening stock entry.

1. Open **Inventory Management**.
2. Choose the manual **Receive stock** action.
3. Select the product and branch (owners may need to specify the branch).
4. Enter the quantity received.
5. Enter a clear reason or reference, such as the supplier receipt number.
6. Confirm the operation.
7. Check the stock balance and movement history.

This action increases stock and records a receipt movement. Do not use it for goods already received against a purchase order, or you will count the same goods twice.

## 8. Adjust stock

Use a stock adjustment to correct a verified difference, such as damaged goods, a stocktake variance or a documented loss.

1. Open **Inventory Management**.
2. Choose **Adjust stock**.
3. Select the product and branch.
4. Enter the adjustment direction and quantity.
5. Explain the reason.
6. Confirm the adjustment.
7. Review the new balance and movement record.

Do not use an adjustment to hide an unexplained difference. Investigate the cause and record an accurate reason. Stock cannot be reduced below zero.

## 9. Make a sale at the POS

1. Open **Point of Sale**.
2. Search for or select the products being purchased.
3. Add the correct quantities to the cart.
4. Review the products and displayed prices.
5. Apply a discount only if your role is authorised. Owner or manager approval is required for discounts.
6. Select the payment method.
7. For M-Pesa, enter the transaction reference when prompted. The code is recorded as **unverified**; entering a code does not prove that the business received the money.
8. Confirm the sale.
9. Review the sale confirmation/receipt.

The backend recalculates the total and checks stock before saving. A successful sale reduces stock and creates a stock movement. If stock is insufficient or a price has changed, review the cart and try again.

### Payment method cautions

- **Cash:** enter the amount received as requested and check any change due.
- **M-Pesa:** record the transaction code and independently confirm payment using the business's merchant-side M-Pesa records. SPARE does not currently verify it with Safaricom.
- **Card or bank transfer:** the method can be recorded, but SPARE does not currently connect to a bank or card terminal to verify settlement.
- **Credit:** the backend has a limited credit-sale and ledger foundation. Do not treat it as a complete customer credit-accounting workflow; payment collection and customer statements are not fully implemented.

Never ask a customer for their M-Pesa PIN, card PIN, CVV or online banking password. Never mark a payment as received solely because a customer shows a message on their phone.

## 10. Review sales and process returns

1. Open **Sales & Orders**.
2. Search or filter the sale.
3. Open the sale and confirm the original items and quantities.
4. An authorised owner or manager should start the return.
5. Select the items and quantities being returned.
6. Enter the reason and refund method.
7. Review and confirm.

The backend checks that the return does not exceed the quantity sold or the sale amount. Returned quantities are added back to the relevant branch stock and recorded in the stock movement history. The sale is marked partially refunded or refunded as appropriate.

Follow the business's actual refund policy and independently confirm that money is returned through the selected payment channel. SPARE does not itself execute a payment-provider refund.

## 11. Manage customers

1. Open **Customers**.
2. Search for an existing customer before creating a duplicate.
3. Add the customer's name and available contact details.
4. Select retail or wholesale type.
5. Enter KRA PIN, discount rate or credit limit only where authorised and appropriate.
6. Save the record.
7. Use the customer record to update details or archive an inactive customer.

Archiving is not the same as deleting historical sales. The customer directory is API-backed. The POS customer picker is not yet fully connected to the live customer directory, so verify customer selection in the current POS workflow.

Customer credit limits are stored, and some credit-sale entries can be created, but complete customer balance management, payment collection and statements are not yet finished. Do not use the displayed profile as a substitute for a reconciled customer ledger.

## 12. Use reports and dashboard

1. Open **Overview** to see the dashboard.
2. Open **Reports & Analytics** for available report views.
3. Select the date range where the screen offers it.
4. Review the sales and inventory information for your permitted branch scope.

Reports reflect data stored in SPARE. They do not independently verify M-Pesa, card or bank settlement. Do not interpret sales revenue as profit unless cost of goods, discounts, returns and other expenses are included in the report definition.

## 13. Daily closing checklist

At the end of a shift:

- Confirm all completed sales have been recorded.
- Compare cash recorded in SPARE with physical cash.
- Reconcile M-Pesa transactions against the business merchant statement or business app.
- Reconcile card and bank payments against the relevant provider/bank records.
- Review unusual discounts, returns and refunds.
- Review stock adjustments and unexpected negative/low stock alerts.
- Secure the till and sign out of SPARE.

## 14. If something goes wrong

- **Cannot sign in:** check username/password and network connection; request a password reset from an authorised administrator.
- **Access denied:** confirm your role and branch assignment with the owner. Do not use another employee's login.
- **Product missing:** check SKU/name and whether the product is active.
- **Insufficient stock:** check the branch stock balance and movement history. Record a receipt only if goods physically arrived.
- **Purchase receipt did not update stock:** check the order status and receipt history before retrying. Do not also create a manual receipt until the first attempt is confirmed not to have succeeded.
- **Sale request failed or browser disconnected:** check Sales & Orders before submitting the same sale again. The checkout uses an idempotency key to help prevent duplicate processing, but staff should still verify the result.
- **Incorrect sale/return:** ask an owner or manager to review it. Do not edit database records directly.
- **Suspected account compromise:** ask an administrator to deactivate/reset the account and review activity.

## 15. Features not yet available

Do not promise or rely on these as completed features:

- Automatic M-Pesa verification or settlement reconciliation with Safaricom.
- Card-terminal or bank payment-provider integration.
- KRA eTIMS integration or fiscal tax invoice transmission.
- Full VAT/tax calculation and persistence.
- Complete customer credit payment collection, balances and statements.
- Full supplier invoice/accounts-payable management.
- Inter-branch stock transfers and approval workflows.
- Automated reorder suggestions and some advanced report exports.

If the business needs one of these, plan it as a separately scoped development feature and update this guide after it is implemented and tested.
