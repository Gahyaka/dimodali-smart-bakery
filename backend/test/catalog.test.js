const { test } = require("node:test");
const assert = require("node:assert/strict");
const {
  getAllProducts,
  getOrderRules,
  getProductMap,
  getSnackboxRecommendations,
} = require("../src/services/catalogService");
const catalog = require("../menu_catalog.json");
const recipes = require("../data/snackbox_recommendations.json");

test("katalog memuat 43 ID unik dengan harga satuan positif", () => {
  const products = getAllProducts();
  assert.equal(products.length, 43);
  assert.equal(catalog.total_products, products.length);
  assert.equal(getProductMap().size, products.length);
  for (const product of products) {
    assert.ok(product.item_id?.trim());
    assert.ok(Number.isInteger(product.price_per_unit) && product.price_per_unit > 0, product.item_id);
  }
});

test("katalog dan aturan pemesanan sama di backend, AI dan data DS", () => {
  for (const other of [require("../../ai/data/menu_catalog.json"), require("../../ds/data/menu_catalog.json")]) {
    assert.deepEqual(other.catalog, catalog.catalog);
    assert.deepEqual(other.order_rules, getOrderRules());
  }
});

test("tiga paket standar seharga Rp10.000 memiliki batas 20 kotak dan tiga hari", () => {
  const packages = getAllProducts().filter((item) => item.category === "Paket Snack Box");
  assert.deepEqual(packages.map((item) => item.item_id).sort(), ["SBX-042", "SBX-043", "SBX-044"]);
  for (const item of packages) {
    assert.equal(item.price_per_unit, 10000, item.item_id);
    assert.equal(item.min_order_po, 20, item.item_id);
    assert.equal(item.po_days, 3, item.item_id);
  }
});

test("rekomendasi memakai aturan jumlah, biaya dus dan waktu persiapan katalog", () => {
  const rules = getOrderRules().snack_box;
  const result = getSnackboxRecommendations();
  assert.equal(result.degraded, false);
  assert.equal(rules.min_order, 20);
  assert.equal(rules.box_packaging_fee, 1000);
  assert.equal(result.min_box_order, rules.min_order);
  assert.equal(result.packaging_fee_per_box, rules.box_packaging_fee);
  assert.equal(result.min_po_days, 3);
});

test("setiap isian rekomendasi ada di katalog dan harga menghitung biaya dus tepat sekali", () => {
  const result = getSnackboxRecommendations();
  assert.equal(result.degraded, false);
  assert.ok(recipes.length > 0);
  const byId = new Map(result.recommendations.map((item) => [item.package_id, item]));
  assert.equal(byId.size, recipes.length);
  for (const recipe of recipes) {
    const id = recipe.package_id;
    const actual = byId.get(id);
    assert.ok(actual && recipe.item_ids.length, id);
    assert.deepEqual(actual.items.map((item) => item.item_id), recipe.item_ids, id);
    const subtotal = recipe.item_ids.reduce((sum, itemId) => {
      const item = catalog.catalog.find((entry) => entry.item_id === itemId);
      assert.ok(item, itemId);
      return sum + item.price_per_unit;
    }, 0);
    const fee = recipe.includes_packaging ? 1000 : 0;
    assert.equal(actual.packaging_fee, fee, id);
    assert.equal(actual.price_per_box, subtotal + fee, id);
    assert.equal(actual.price_per_box, recipe.estimated_price_per_box, id);
  }
});
