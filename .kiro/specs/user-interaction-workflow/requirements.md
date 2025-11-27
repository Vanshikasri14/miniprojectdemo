# Requirements Document: User Interaction Workflow

## Introduction

This feature adds user interaction and approval steps to the AutoML workflow. Currently, the platform runs fully automated without showing intermediate results or asking for user confirmation. This enhancement will make the workflow interactive, allowing users to review and approve each stage before proceeding.

## Glossary

- **Workflow**: The sequence of 8 agents that process an ML problem from problem understanding to deployment
- **Agent**: An autonomous component that performs a specific task in the ML pipeline
- **Approval Step**: A point in the workflow where execution pauses and waits for user confirmation
- **Intermediate Results**: Data, visualizations, or artifacts produced by an agent that should be shown to the user
- **User Preferences**: Settings that control workflow behavior (auto-approve, skip steps, etc.)

## Requirements

### Requirement 1: User Approval for Critical Steps

**User Story:** As a user, I want to review and approve critical decisions in the ML workflow, so that I have control over the process and can make informed choices.

#### Acceptance Criteria

1. WHEN an agent completes a critical step THEN the system SHALL pause the workflow and display results to the user
2. WHEN the user is presented with results THEN the system SHALL provide clear options to approve, reject, or modify the results
3. WHEN the user approves results THEN the system SHALL continue to the next agent
4. WHEN the user rejects results THEN the system SHALL allow the agent to retry with different parameters
5. WHERE the user has enabled auto-approve mode THEN the system SHALL skip approval steps and continue automatically

### Requirement 2: Synthetic Data Review

**User Story:** As a user, I want to see and approve synthetic data before it's used for training, so that I can verify it matches my problem requirements.

#### Acceptance Criteria

1. WHEN the Data Collection Agent generates synthetic data THEN the system SHALL display a preview of the data to the user
2. WHEN displaying synthetic data THEN the system SHALL show data statistics, column types, and sample rows
3. WHEN the user reviews synthetic data THEN the system SHALL provide options to accept, regenerate with different parameters, or upload their own data
4. WHEN the user accepts synthetic data THEN the system SHALL proceed to preprocessing
5. WHEN the user requests regeneration THEN the system SHALL allow modification of data generation parameters

### Requirement 3: Preprocessing Configuration

**User Story:** As a user, I want to review and configure preprocessing steps, so that I can ensure data is cleaned and transformed appropriately.

#### Acceptance Criteria

1. WHEN the Preprocessing Agent analyzes data THEN the system SHALL display detected issues and proposed transformations
2. WHEN displaying preprocessing plan THEN the system SHALL show missing value handling, outlier detection, and encoding strategies
3. WHEN the user reviews preprocessing THEN the system SHALL allow enabling, disabling, or modifying individual steps
4. WHEN the user approves preprocessing THEN the system SHALL execute the transformations and show before/after statistics
5. WHEN preprocessing completes THEN the system SHALL display the cleaned dataset preview before continuing

### Requirement 4: Feature Engineering Visibility

**User Story:** As a user, I want to see what features are being created and why, so that I can understand the model inputs.

#### Acceptance Criteria

1. WHEN the Feature Engineering Agent creates features THEN the system SHALL display the list of new features with descriptions
2. WHEN displaying features THEN the system SHALL show feature importance scores and correlations
3. WHEN the user reviews features THEN the system SHALL allow selecting or deselecting specific features
4. WHEN the user approves features THEN the system SHALL proceed to model training with the selected features
5. WHEN feature engineering is skipped THEN the system SHALL clearly indicate why and ask for user confirmation

### Requirement 5: Model Selection and Training Approval

**User Story:** As a user, I want to choose which models to train and see training progress, so that I can make informed decisions about model selection.

#### Acceptance Criteria

1. WHEN the Training Agent proposes models THEN the system SHALL display recommended algorithms with justifications
2. WHEN displaying model options THEN the system SHALL show expected training time and resource requirements
3. WHEN the user reviews models THEN the system SHALL allow selecting multiple models to train and compare
4. WHEN training starts THEN the system SHALL display real-time progress and intermediate metrics
5. WHEN training completes THEN the system SHALL show model comparison results before proceeding

### Requirement 6: Deployment Decision

**User Story:** As a user, I want to explicitly decide whether to deploy the model, so that I don't accidentally deploy to production.

#### Acceptance Criteria

1. WHEN the Deployment Agent is reached THEN the system SHALL ask the user if deployment is desired
2. WHEN asking about deployment THEN the system SHALL display deployment options (API, batch, edge, etc.)
3. WHEN the user chooses to deploy THEN the system SHALL show deployment configuration options
4. WHEN the user chooses to skip deployment THEN the system SHALL proceed to report generation without deploying
5. WHEN deployment completes THEN the system SHALL display deployment endpoints and usage instructions

### Requirement 7: Workflow State Persistence

**User Story:** As a user, I want to pause and resume my workflow at any approval step, so that I can review results at my own pace.

#### Acceptance Criteria

1. WHEN the workflow reaches an approval step THEN the system SHALL save the current state to the database
2. WHEN the user closes the browser THEN the system SHALL preserve the workflow state and pending approval
3. WHEN the user returns THEN the system SHALL display the pending approval with all context
4. WHEN the user approves after resuming THEN the system SHALL continue from the saved state
5. WHEN a workflow is paused for more than 24 hours THEN the system SHALL send a reminder notification

### Requirement 8: Approval History and Audit Trail

**User Story:** As a user, I want to see what decisions I made during the workflow, so that I can understand how the final model was created.

#### Acceptance Criteria

1. WHEN the user makes an approval decision THEN the system SHALL record the decision with timestamp and reasoning
2. WHEN displaying workflow history THEN the system SHALL show all approval points with user choices
3. WHEN the workflow completes THEN the system SHALL include approval history in the final report
4. WHEN the user views a completed run THEN the system SHALL allow reviewing all approval decisions
5. WHEN exporting results THEN the system SHALL include the complete audit trail

### Requirement 9: Configurable Automation Level

**User Story:** As a user, I want to control how much automation vs. interaction I want, so that I can balance speed with control.

#### Acceptance Criteria

1. WHEN creating a new run THEN the system SHALL allow the user to select an automation level (full manual, semi-auto, full auto)
2. WHEN full manual mode is selected THEN the system SHALL require approval at every agent
3. WHEN semi-auto mode is selected THEN the system SHALL require approval only at critical steps (data, model selection, deployment)
4. WHEN full auto mode is selected THEN the system SHALL run without interruption and show final results
5. WHERE automation preferences are saved THEN the system SHALL remember the user's choice for future runs

### Requirement 10: Intermediate Results Visualization

**User Story:** As a user, I want to see visualizations of intermediate results, so that I can better understand what each agent is doing.

#### Acceptance Criteria

1. WHEN displaying data THEN the system SHALL show distribution plots, correlation matrices, and summary statistics
2. WHEN displaying preprocessing results THEN the system SHALL show before/after comparisons with visualizations
3. WHEN displaying feature importance THEN the system SHALL show bar charts and correlation heatmaps
4. WHEN displaying model results THEN the system SHALL show confusion matrices, ROC curves, and metric comparisons
5. WHEN displaying any results THEN the system SHALL allow downloading visualizations as images

## Non-Functional Requirements

### Performance
- Approval steps should load within 2 seconds
- Visualizations should render within 3 seconds
- State persistence should not add more than 500ms overhead

### Usability
- Approval interfaces should be intuitive and require minimal explanation
- Default options should be pre-selected based on best practices
- Users should be able to skip to full auto mode at any approval step

### Reliability
- Workflow state must be persisted reliably to prevent data loss
- Approval timeouts should be configurable (default: no timeout)
- System should handle browser disconnections gracefully
