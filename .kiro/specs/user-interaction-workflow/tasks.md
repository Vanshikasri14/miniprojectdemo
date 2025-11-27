# Implementation Plan: User Interaction Workflow

- [x] 1. Database Schema and Models


  - Create database migration for approval tables
  - Implement ApprovalRequest model
  - Implement ApprovalDecision model
  - Implement ApprovalConfig model
  - Add indexes for performance
  - _Requirements: 7.1, 8.1_






- [ ] 2. Approval Manager Backend Service
  - [x] 2.1 Implement ApprovalManager class


    - Create approval request creation method
    - Implement wait_for_approval with async polling
    - Implement submit_approval method

    - Add get_pending_approvals query method

    - _Requirements: 1.1, 1.2, 1.3_


  - [ ] 2.2 Add approval state management
    - Implement approval status transitions
    - Add approval expiration handling


    - Implement timeout logic


    - Add auto-approve on timeout feature
    - _Requirements: 7.5, 1.5_





  - [ ] 2.3 Write unit tests for ApprovalManager
    - Test approval creation

    - Test wait and submit flows
    - Test timeout handling

    - Test concurrent approvals

    - _Requirements: 1.1, 1.2, 1.3_

- [ ] 3. Enhanced Workflow Orchestrator
  - [ ] 3.1 Add approval integration to orchestrator
    - Implement _execute_agent_with_approval method

    - Add approval config loading
    - Integrate approval checks between agents
    - Handle approval decisions (approve/reject/skip)

    - _Requirements: 1.1, 1.3, 1.4_

  - [x] 3.2 Implement workflow pause/resume




    - Save workflow state when paused
    - Load and resume paused workflows
    - Handle state restoration after restart




    - _Requirements: 7.1, 7.2, 7.3_

  - [ ] 3.3 Add automation level support
    - Implement FULL_MANUAL mode (approve all agents)
    - Implement SEMI_AUTO mode (approve critical steps only)


    - Implement FULL_AUTO mode (no approvals)


    - Add automation level configuration
    - _Requirements: 9.1, 9.2, 9.3, 9.4_





  - [ ] 3.4 Write integration tests for workflow with approvals
    - Test workflow pause at approval points


    - Test workflow resume after approval



    - Test all automation levels
    - Test approval rejection and retry
    - _Requirements: 1.1, 7.3, 9.2, 9.3_

- [ ] 4. Agent Approval Data Preparation
  - [ ] 4.1 Update DataCollectionAgent for approval
    - Implement prepare_approval_data for synthetic data
    - Include data preview, statistics, and column info
    - Add data regeneration options
    - Implement apply_user_modifications for data params
    - _Requirements: 2.1, 2.2, 2.3_




  - [ ] 4.2 Update PreprocessingAgent for approval
    - Implement prepare_approval_data for preprocessing plan
    - Show detected issues and proposed transformations
    - Include before/after statistics
    - Implement apply_user_modifications for preprocessing config
    - _Requirements: 3.1, 3.2, 3.3, 3.4_

  - [ ] 4.3 Update FeatureEngineeringAgent for approval
    - Implement prepare_approval_data for features
    - Show feature list with descriptions
    - Include feature importance and correlations



    - Implement apply_user_modifications for feature selection
    - _Requirements: 4.1, 4.2, 4.3_

  - [ ] 4.4 Update TrainingAgent for approval
    - Implement prepare_approval_data for model selection
    - Show recommended algorithms with justifications
    - Include training time estimates
    - Implement apply_user_modifications for model selection
    - _Requirements: 5.1, 5.2, 5.3_

  - [ ] 4.5 Update DeploymentAgent for approval
    - Implement prepare_approval_data for deployment decision
    - Show deployment options and configurations
    - Make deployment optional based on user choice
    - Implement apply_user_modifications for deployment config
    - _Requirements: 6.1, 6.2, 6.3, 6.4_

  - [ ] 4.6 Write unit tests for agent approval data
    - Test each agent's prepare_approval_data method
    - Test modification application
    - Test data format and completeness
    - _Requirements: 2.1, 3.1, 4.1, 5.1, 6.1_

- [ ] 5. API Endpoints for Approvals
  - [ ] 5.1 Create approval API routes
    - POST /api/v1/approvals/{approval_id}/approve
    - POST /api/v1/approvals/{approval_id}/reject
    - POST /api/v1/approvals/{approval_id}/skip
    - GET /api/v1/runs/{run_id}/approvals/pending
    - GET /api/v1/runs/{run_id}/approvals/history
    - _Requirements: 1.2, 8.2_

  - [ ] 5.2 Add WebSocket support for real-time updates
    - Implement WebSocket connection endpoint
    - Send approval_required events to frontend
    - Send workflow_progress events
    - Handle client reconnection
    - _Requirements: 1.1, 7.3_

  - [ ] 5.3 Update run creation endpoint
    - Add automation_level parameter to RunRequest
    - Add approval_config to run creation
    - Set default to FULL_AUTO for backward compatibility
    - _Requirements: 9.1_

  - [ ] 5.4 Write API integration tests
    - Test approval submission endpoints
    - Test WebSocket events
    - Test pending approvals query
    - Test approval history
    - _Requirements: 1.2, 8.2_

- [ ] 6. Frontend Approval Components
  - [ ] 6.1 Create ApprovalModal component
    - Design modal layout and styling
    - Implement approval header with agent info
    - Create approval content area
    - Add approval action buttons
    - _Requirements: 1.2_

  - [ ] 6.2 Create agent-specific approval views
    - DataReviewApproval component (for synthetic data)
    - PreprocessingApproval component (for preprocessing plan)
    - FeatureApproval component (for feature selection)
    - ModelSelectionApproval component (for model choice)
    - DeploymentApproval component (for deployment decision)
    - _Requirements: 2.2, 3.2, 4.2, 5.2, 6.2_

  - [ ] 6.3 Add visualization components
    - DataPreview component (table with pagination)
    - StatisticsDisplay component (summary stats)
    - DistributionPlots component (histograms, box plots)
    - CorrelationMatrix component (heatmap)
    - FeatureImportance component (bar chart)
    - _Requirements: 10.1, 10.2, 10.3, 10.4_

  - [ ] 6.4 Implement approval modification forms
    - Data generation parameter form
    - Preprocessing configuration form
    - Feature selection checkboxes
    - Model selection multi-select
    - Deployment configuration form
    - _Requirements: 2.3, 3.3, 4.3, 5.3, 6.3_

- [ ] 7. Frontend WebSocket Integration
  - [ ] 7.1 Implement WebSocket connection
    - Create WebSocket service
    - Handle connection and reconnection
    - Subscribe to run-specific events
    - _Requirements: 7.3_

  - [ ] 7.2 Add real-time approval notifications
    - Show notification when approval needed
    - Auto-open approval modal
    - Update UI when approval submitted
    - _Requirements: 1.1_

  - [ ] 7.3 Update RunDetails page
    - Show pending approval indicator
    - Display approval modal when needed
    - Show approval history section
    - Add "Resume Workflow" button for paused runs
    - _Requirements: 7.3, 8.2_

- [ ] 8. Frontend Automation Level Selector
  - [ ] 8.1 Add automation level to NewRun page
    - Create radio button group for automation levels
    - Add descriptions for each level
    - Save user preference
    - _Requirements: 9.1, 9.5_

  - [ ] 8.2 Add "Switch to Auto" option in approval modal
    - Add button to skip remaining approvals
    - Update run automation level
    - Continue workflow automatically
    - _Requirements: 9.4_

- [ ] 9. Approval History and Audit Trail
  - [ ] 9.1 Create approval history display
    - Show timeline of all approvals
    - Display decision and reasoning for each
    - Show modifications made by user
    - _Requirements: 8.1, 8.2_

  - [ ] 9.2 Add approval history to final report
    - Include approval decisions in report
    - Show audit trail with timestamps
    - Export approval history with results
    - _Requirements: 8.3, 8.5_

- [ ] 10. Testing and Validation
  - [ ] 10.1 End-to-end testing
    - Test complete workflow with all approval steps
    - Test each automation level
    - Test approval rejection and retry
    - Test workflow pause and resume
    - _Requirements: All_

  - [ ] 10.2 User acceptance testing
    - Test with real users
    - Gather feedback on UX
    - Verify all approval points work correctly
    - Test on different browsers
    - _Requirements: All_

  - [ ] 10.3 Performance testing
    - Test approval response time
    - Test with large datasets
    - Test concurrent approvals
    - Test WebSocket scalability
    - _Requirements: Non-functional_

- [ ] 11. Documentation and Migration
  - [ ] 11.1 Update user documentation
    - Document approval workflow
    - Explain automation levels
    - Provide examples of each approval type
    - Create video tutorials
    - _Requirements: All_

  - [ ] 11.2 Create migration guide
    - Document changes for existing users
    - Explain default behavior (FULL_AUTO)
    - Guide users to interactive mode
    - _Requirements: 9.4_

  - [ ] 11.3 Add in-app help
    - Add tooltips to approval modals
    - Create onboarding tour
    - Add contextual help for each approval type
    - _Requirements: All_

- [ ] 12. Final Integration and Deployment
  - [ ] 12.1 Integration testing
    - Test all components together
    - Verify database migrations
    - Test backward compatibility
    - _Requirements: All_

  - [ ] 12.2 Deployment preparation
    - Create deployment checklist
    - Prepare rollback plan
    - Set up monitoring for approvals
    - _Requirements: All_

  - [ ] 12.3 Gradual rollout
    - Deploy to staging environment
    - Test with beta users
    - Monitor for issues
    - Deploy to production
    - _Requirements: All_
