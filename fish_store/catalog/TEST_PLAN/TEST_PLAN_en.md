# Test Plan for Fish Catalog (Stage 3)

## 1. Test Plan Identifier
TP-FISH-2026-03

## 2. Introduction
This test plan covers the view layer of the Fish Catalog Django application as part of the third stage of development. The goal is to verify correct URL routing, status codes, template rendering, context data, filtering by kind, and sorting by various attributes (including optional fields). Testing is performed using Django's test client with GET requests only.

## 3. Test Items
- ProductListView (catalog.views.ProductListView)
- ProductDetailView (catalog.views.ProductDetailView)
- AboutView (catalog.views.AboutView)

## 4. Features to be Tested
- Product list page (template, context, empty state)
- Product detail page (template, context, 404 handling)
- About page (template, content)
- Filtering products by kind (type parameter)
- Sorting products by name (default), price, weight, quality rating (optional), kind name
- Combination of filter and sort
- URL reverse resolution

## 5. Features NOT to be Tested
- Authentication and authorization
- Forms for create/edit/delete (POST requests)
- Admin interface
- API endpoints (none exist)
- Database migrations (assumed working)
- Model validation and managers (covered in model tests)

## 6. Approach
- Use Django's test client (django.test.TestCase)
- Simulate GET requests with query parameters
- Assert status codes, used templates, context data content
- For sorting, compare order of products in response context
- For filtering, verify only matching products appear
- Coverage measurement with coverage.py

## 7. Item Pass/Fail Criteria
- Each test passes if:
  - HTTP status code matches expected (200 or 404)
  - Correct template is used (check via response.templates)
  - Context contains expected keys and non-empty (if required)
  - For sorting: product order matches expected order
  - For filtering: only products matching criteria are present
- Fail otherwise.

## 8. Suspension Criteria
- More than 30% of tests fail
- Critical database errors during test setup
- Missing required modules (selenium, etc. - not used in these tests)

## 9. Test Deliverables
- Test code: catalog/tests/test_routes.py, catalog/tests/test_content.py, catalog/tests/test_models.py
- Test execution report (console output)
- Coverage report (HTML or text)
- This test plan
- Test case matrix (see below)

## Test Case Matrix

| ID    | Сценарий                                      | URL / параметры                          | Метод | Ожидаемый результат                                      | Приоритет |
|-------|-----------------------------------------------|------------------------------------------|-------|----------------------------------------------------------|-----------|
| TC-01 | Главная страница каталога                     | /                                        | GET   | Status 200, шаблон product_list.html                     | High      |
| TC-02 | Список содержит объекты                       | /                                        | GET   | Status 200, context['products'] не пуст                  | High      |
| TC-03 | Фильтрация по виду                            | /?type=1                                 | GET   | Status 200, только товары вида 1                         | High      |
| TC-04 | Сортировка по имени (ASC)                     | /?sort=name&direction=asc                | GET   | Status 200, товары упорядочены по имени А→Я              | High      |
| TC-05 | Сортировка по цене (убыв.)                    | /?sort=price_per_kg&direction=desc       | GET   | Status 200, товары упорядочены по убыванию цены          | High      |
| TC-06 | Сортировка по рейтингу (необязат. атрибут)    | /?sort=quality_rating&direction=desc     | GET   | Status 200, сортировка работает, NULL в конце            | Medium    |
| TC-07 | Детальная страница товара                     | /product/1/                              | GET   | Status 200, context['product'] содержит правильный объект| High      |
| TC-08 | Несуществующий товар                          | /product/999/                            | GET   | Status 404                                               | High      |
| TC-09 | Страница About                                | /about/                                  | GET   | Status 200, шаблон about.html, содержит текст            | Medium    |
| TC-10 | Пустой список товаров                         | /                                        | GET   | Status 200, список пуст, отображается сообщение          | Medium    |
| TC-11 | Сортировка по названию вида                   | /?sort=kind__name                        | GET   | Status 200, товары упорядочены по виду                   | Medium    |
| TC-12 | Комбинация фильтрации и сортировки            | /?type=1&sort=price_per_kg               | GET   | Status 200, отфильтрованы товары вида 1, отсортированы по цене | High |