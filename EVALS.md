# Evaluation Strategy

## Objective

The objective of this evaluation is to verify that the MomBuyer AI system produces accurate, consistent, and reliable product comparisons and recommendations based on user inputs.

The evaluation focuses on:

- Correct product filtering
- Logical comparison
- Recommendation quality
- System reliability
- Handling of edge cases
- User experience

---

## Evaluation Approach

The system was tested using predefined manual test cases.

Each test case includes:

- Input conditions
- Expected behavior
- Actual result
- Status (Pass/Fail)

The evaluation simulates real user scenarios such as budget filtering, product comparison, and invalid inputs.

---

## Test Environment

Application: Streamlit App  
Language: Python  
Data Source: Local JSON dataset  
Execution Mode: Local machine  

---

# Test Cases

## Test Case 1 — Basic Product Filtering

Input:

Category: Stroller  
Budget: 2000  

Expected Result:

System displays only stroller products within the budget.

Actual Result:

Correct products were displayed.

Status:

PASS

---

## Test Case 2 — Budget Constraint Handling

Input:

Category: Car Seat  
Budget: 1500  

Expected Result:

System returns products priced less than or equal to 1500.

Actual Result:

Only products within budget were shown.

Status:

PASS

---

## Test Case 3 — Product Comparison Logic

Input:

Compare two products:

- Product A
- Product B

Expected Result:

System shows differences in:

- Price
- Weight
- Safety rating
- Features

Actual Result:

All comparison attributes were displayed correctly.

Status:

PASS

---

## Test Case 4 — Recommendation Generation

Input:

Category: Stroller  
Budget: 2500  

Expected Result:

System recommends the best product based on:

- Safety rating
- Price
- Features

Actual Result:

System generated a reasonable recommendation.

Status:

PASS

---

## Test Case 5 — No Matching Products

Input:

Category: Stroller  
Budget: 100  

Expected Result:

System displays:

"No matching products found"

Actual Result:

Correct message displayed.

Status:

PASS

---

## Test Case 6 — Large Budget Range

Input:

Category: Baby Carrier  
Budget: 10000  

Expected Result:

System displays all available products.

Actual Result:

All products were shown.

Status:

PASS

---

## Test Case 7 — Invalid Category Handling

Input:

Category: Toy  

Expected Result:

System handles invalid category gracefully.

Actual Result:

System displayed an informative message.

Status:

PASS

---

## Test Case 8 — Missing Input Handling

Input:

User does not select category.

Expected Result:

System prompts user to select required input.

Actual Result:

System displayed validation message.

Status:

PASS

---

## Test Case 9 — Performance Test

Input:

Normal query execution.

Expected Result:

Response time less than 2 seconds.

Actual Result:

Response time approximately 1 second.

Status:

PASS

---

## Test Case 10 — Data Integrity Test

Input:

Load product dataset.

Expected Result:

System reads JSON file correctly.

Actual Result:

Dataset loaded without errors.

Status:

PASS

---

# Evaluation Metrics

Accuracy

The system returns correct products based on filters.

Reliability

The application runs without crashes.

Consistency

Same input produces the same output.

Usability

Results are easy to read and understand.

Performance

System responds quickly to user input.

---

# Limitations

- Evaluation performed on small dataset
- Manual testing only
- No automated testing framework

---

# Future Evaluation Improvements

- Add unit tests using pytest
- Add automated regression testing
- Perform load testing
- Collect user feedback metrics
- Evaluate recommendation quality using scoring metrics
