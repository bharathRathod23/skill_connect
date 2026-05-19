# Product Guidelines

## Voice & Tone

### Brand Voice

TODO: brand voice description

### Voice Attributes

- **TODO: attribute 1:** TODO: attribute 1 description
- **TODO: attribute 2:** TODO: attribute 2 description
- **TODO: attribute 3:** TODO: attribute 3 description

### Tone Variations by Context

| Context        | Tone                 | Example                 |
| -------------- | -------------------- | ----------------------- |
| Success states | TODO: success tone     | TODO: success example     |
| Error states   | TODO: error tone       | TODO: error example       |
| Onboarding     | TODO: onboarding tone  | TODO: onboarding example  |
| Empty states   | TODO: empty state tone | TODO: empty state example |

### Words We Use

- TODO: preferred word 1
- TODO: preferred word 2
- TODO: preferred word 3

### Words We Avoid

- TODO: avoided word 1
- TODO: avoided word 2
- TODO: avoided word 3

## Messaging Guidelines

### Core Messages

**Primary Message:**

> TODO: primary message

**Supporting Messages:**

1. TODO: supporting message 1
2. TODO: supporting message 2
3. TODO: supporting message 3

### Message Hierarchy

1. **Must Communicate:** TODO: must communicate
2. **Should Communicate:** TODO: should communicate
3. **Could Communicate:** TODO: could communicate

### Audience-Specific Messaging

| Audience       | Key Message   | Proof Points |
| -------------- | ------------- | ------------ |
| TODO: audience 1 | TODO: message 1 | TODO: proof 1  |
| TODO: audience 2 | TODO: message 2 | TODO: proof 2  |

## Design Principles

### Principle 1: TODO: principle 1 name

TODO: principle 1 description

**Do:**

- TODO: principle 1 do 1
- TODO: principle 1 do 2

**Don't:**

- TODO: principle 1 dont 1
- TODO: principle 1 dont 2

### Principle 2: TODO: principle 2 name

TODO: principle 2 description

**Do:**

- TODO: principle 2 do 1
- TODO: principle 2 do 2

**Don't:**

- TODO: principle 2 dont 1
- TODO: principle 2 dont 2

### Principle 3: TODO: principle 3 name

TODO: principle 3 description

**Do:**

- TODO: principle 3 do 1
- TODO: principle 3 do 2

**Don't:**

- TODO: principle 3 dont 1
- TODO: principle 3 dont 2

## Accessibility Standards

### Compliance Target

TODO: accessibility standard (e.g., WCAG 2.1 AA)

### Core Requirements

#### Perceivable

- All images have meaningful alt text
- Color is not the only means of conveying information
- Text has minimum contrast ratio of 4.5:1
- Content is readable at 200% zoom

#### Operable

- All functionality available via keyboard
- No content flashes more than 3 times per second
- Skip navigation links provided
- Focus indicators clearly visible

#### Understandable

- Language is clear and simple
- Navigation is consistent
- Error messages are descriptive and helpful
- Labels and instructions are clear

#### Robust

- Valid HTML markup
- ARIA labels used appropriately
- Compatible with assistive technologies
- Progressive enhancement approach

### Testing Requirements

- Screen reader testing with TODO: screen reader
- Keyboard-only navigation testing
- Color contrast verification
- Automated accessibility scans

## Error Handling Philosophy

### Error Prevention

- Validate input early and often
- Provide clear constraints and requirements upfront
- Use inline validation where appropriate
- Confirm destructive actions

### Error Communication

#### Principles

1. **Be specific:** Tell users exactly what went wrong
2. **Be helpful:** Explain how to fix the problem
3. **Be human:** Use friendly, non-technical language
4. **Be timely:** Show errors as soon as they're detected

#### Error Message Structure

```
[What happened] + [Why it happened (if relevant)] + [How to fix it]
```

#### Examples

| Bad             | Good                                                 |
| --------------- | ---------------------------------------------------- |
| "Invalid input" | "Email address must include @ symbol"                |
| "Error 500"     | "We couldn't save your changes. Please try again."   |
| "Failed"        | "Unable to connect. Check your internet connection." |

### Error States

| Severity | Visual Treatment       | User Action Required |
| -------- | ---------------------- | -------------------- |
| Info     | TODO: info treatment     | Optional             |
| Warning  | TODO: warning treatment  | Recommended          |
| Error    | TODO: error treatment    | Required             |
| Critical | TODO: critical treatment | Immediate            |

### Recovery Patterns

- Auto-save user progress where possible
- Provide clear "try again" actions
- Offer alternative paths when primary fails
- Preserve user input on errors
