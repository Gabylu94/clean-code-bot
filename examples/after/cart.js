/**
 * Shopping cart module with discount calculation.
 * @module Cart
 */

const BULK_QUANTITY_THRESHOLD = 10;
const BULK_DISCOUNT_RATE = 0.1;
const ORDER_TOTAL_THRESHOLD = 100;
const ORDER_DISCOUNT_RATE = 0.05;

/**
 * Represents a single item in the cart.
 */
class CartItem {
  /**
   * @param {string} name - Product name.
   * @param {number} price - Unit price in dollars.
   * @param {number} quantity - Number of units.
   */
  constructor(name, price, quantity) {
    this.name = name;
    this.price = price;
    this.quantity = quantity;
  }

  /**
   * Calculate the subtotal for this item before discounts.
   * @returns {number} Raw subtotal.
   */
  subtotal() {
    return this.price * this.quantity;
  }

  /**
   * Calculate the subtotal with bulk discount applied when applicable.
   * @returns {number} Discounted subtotal.
   */
  discountedSubtotal() {
    const raw = this.subtotal();
    if (this.quantity > BULK_QUANTITY_THRESHOLD) {
      return raw * (1 - BULK_DISCOUNT_RATE);
    }
    return raw;
  }
}

/**
 * Manages a collection of cart items and computes totals.
 */
class ShoppingCart {
  constructor() {
    /** @type {CartItem[]} */
    this.items = [];
  }

  /**
   * Add a product to the cart. If it already exists, increase its quantity.
   * @param {string} name - Product name.
   * @param {number} price - Unit price.
   * @param {number} quantity - Quantity to add.
   */
  addItem(name, price, quantity) {
    const existing = this.items.find((item) => item.name === name);
    if (existing) {
      existing.quantity += quantity;
      return;
    }
    this.items.push(new CartItem(name, price, quantity));
  }

  /**
   * Remove a product from the cart by name.
   * @param {string} name - Product name to remove.
   * @returns {boolean} True if the item was found and removed.
   */
  removeItem(name) {
    const index = this.items.findIndex((item) => item.name === name);
    if (index === -1) {
      return false;
    }
    this.items.splice(index, 1);
    return true;
  }

  /**
   * Compute the cart total with all applicable discounts.
   * @returns {number} Final total in dollars.
   */
  calculateTotal() {
    const subtotal = this.items.reduce(
      (sum, item) => sum + item.discountedSubtotal(),
      0
    );
    if (subtotal > ORDER_TOTAL_THRESHOLD) {
      return subtotal * (1 - ORDER_DISCOUNT_RATE);
    }
    return subtotal;
  }

  /**
   * Print a formatted summary of the cart to the console.
   */
  printSummary() {
    this.items.forEach((item) => {
      console.log(`${item.name} x${item.quantity} @ $${item.price.toFixed(2)}`);
    });
    console.log(`Total: $${this.calculateTotal().toFixed(2)}`);
  }
}

module.exports = { ShoppingCart, CartItem };
