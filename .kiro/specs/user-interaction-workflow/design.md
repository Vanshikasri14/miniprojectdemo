# Design Document: User Interaction Workflow

## Overview

This design adds interactive approval steps to the AutoML workflow, transforming it from a fully automated pipeline into a user-guided process. The system will pause at critical decision points, display intermediate results, and wait for user approval before proceeding.

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Run Details  │  │  Approval    │  │ Visualization │     │
│  │    Page      │  │   Modal      │  │   Components  │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ WebSocket + REST API
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                        Backend                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │  Workflow    │  │   Approval   │  │   Results    │     │
│  │ Orchestrator │  │   Manager    │  │   Storage    │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              Agent Execution Layer                    │  │
│  │  Each agent can request approval before/after exec   │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                      Database                                │
│  - Workflow State                                            │
│  - Approval Requests                                         │
│  - Approval Decisions                                        │
│  - Intermediate Results                                      │
└─────────────────────────────────────────────────────────────┘
```

### Workflow State Machine

```
[Agent Executing] 
      │
      ▼
[Agent Completed] ──────► [Check if Approval Required]
                                    │
                          ┌─────────┴─────────┐
                          │                   │
                    [Yes Required]      [No - Continue]
                          │                   │
                          ▼                   ▼
                  [Create Approval      [Next Agent]
                   Request]
                          │
                          ▼
                  [Wait for User]
                          │
                ┌─────────┴─────────┐
                │                   │
          [Approved]          [Rejected]
                │                   │
                ▼                   ▼
          [Next Agent]        [Retry Agent]
```

## Components and Interfaces

### 1. Approval Manager (Backend)

**Purpose**: Manages approval requests and user decisions

**Interface**:
```python
class ApprovalManager:
    async def create_approval_request(
        self,
        run_id: str,
        agent_name: str,
        approval_type: ApprovalType,
        data: Dict[str, Any],
        options: List[ApprovalOption]
    ) -> ApprovalRequest
    
    async def wait_for_approval(
        self,
        approval_id: str,
        timeout: Optional[int] = None
    ) -> ApprovalDecision
    
    async def submit_approval(
        self,
        approval_id: str,
        decision: str,
        modifications: Optional[Dict] = None
    ) -> ApprovalDecision
    
    async def get_pending_approvals(
        self,
        run_id: str
    ) -> List[ApprovalRequest]
```

### 2. Enhanced Workflow Orchestrator

**Purpose**: Coordinates agent execution with approval steps

**Changes**:
```python
class MLWorkflowOrchestrator:
    def __init__(self):
        self.approval_manager = ApprovalManager()
        # ... existing code
    
    async def _execute_agent_with_approval(
        self,
        agent: BaseAgent,
        state: WorkflowState,
        approval_config: ApprovalConfig
    ) -> WorkflowState:
        # Execute agent
        result_state = await agent.execute(state)
        
        # Check if approval required
        if approval_config.requires_approval(agent.name, state):
            # Create approval request
            approval = await self.approval_manager.create_approval_request(
                run_id=state["run_id"],
                agent_name=agent.name,
                approval_type=approval_config.get_type(agent.name),
                data=result_state.get("approval_data", {}),
                options=approval_config.get_options(agent.name)
            )
            
            # Wait for user decision
            decision = await self.approval_manager.wait_for_approval(
                approval.id,
                timeout=approval_config.timeout
            )
            
            # Handle decision
            if decision.action == "approve":
                return result_state
            elif decision.action == "reject":
                # Retry with modifications
                state.update(decision.modifications)
                return await agent.execute(state)
            elif decision.action == "skip":
                # Skip this agent
                return state
        
        return result_state
```

### 3. Agent Approval Interface

**Purpose**: Standardize how agents request approval

**Interface**:
```python
class BaseAgent:
    async def prepare_approval_data(
        self,
        state: WorkflowState
    ) -> Dict[str, Any]:
        """Prepare data to show user for approval."""
        pass
    
    async def apply_user_modifications(
        self,
        state: WorkflowState,
        modifications: Dict[str, Any]
    ) -> WorkflowState:
        """Apply user modifications to state."""
        pass
```

### 4. Frontend Approval Modal

**Purpose**: Display approval requests to users

**Component Structure**:
```typescript
interface ApprovalModalProps {
  approval: ApprovalRequest;
  onApprove: (modifications?: any) => void;
  onReject: (reason?: string) => void;
  onSkip: () => void;
}

const ApprovalModal: React.FC<ApprovalModalProps> = ({
  approval,
  onApprove,
  onReject,
  onSkip
}) => {
  return (
    <Modal>
      <ApprovalHeader agent={approval.agentName} />
      <ApprovalContent data={approval.data} />
      <ApprovalOptions options={approval.options} />
      <ApprovalActions
        onApprove={onApprove}
        onReject={onReject}
        onSkip={onSkip}
      />
    </Modal>
  );
};
```

## Data Models

### ApprovalRequest

```python
class ApprovalRequest(BaseModel):
    approval_id: UUID
    run_id: UUID
    agent_name: str
    approval_type: ApprovalType  # DATA_REVIEW, CONFIG_REVIEW, DECISION
    status: ApprovalStatus  # PENDING, APPROVED, REJECTED, SKIPPED
    data: Dict[str, Any]  # Data to display to user
    options: List[ApprovalOption]  # Available actions
    created_at: datetime
    expires_at: Optional[datetime]
```

### ApprovalDecision

```python
class ApprovalDecision(BaseModel):
    approval_id: UUID
    action: str  # approve, reject, skip
    modifications: Optional[Dict[str, Any]]
    reason: Optional[str]
    decided_at: datetime
    decided_by: str  # user_id
```

### ApprovalConfig

```python
class ApprovalConfig(BaseModel):
    automation_level: AutomationLevel  # FULL_MANUAL, SEMI_AUTO, FULL_AUTO
    required_approvals: List[str]  # Agent names requiring approval
    timeout: Optional[int]  # Seconds to wait for approval
    auto_approve_on_timeout: bool
```

### ApprovalType

```python
class ApprovalType(str, Enum):
    DATA_REVIEW = "data_review"  # Review generated/collected data
    CONFIG_REVIEW = "config_review"  # Review configuration
    DECISION = "decision"  # Make a decision (deploy yes/no)
    RESULTS_REVIEW = "results_review"  # Review agent results
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Approval Request Creation
*For any* agent execution that requires approval, when the agent completes, an approval request should be created and the workflow should pause
**Validates: Requirements 1.1**

### Property 2: Workflow Pause Consistency
*For any* pending approval request, the workflow should remain paused until a decision is made, and no subsequent agents should execute
**Validates: Requirements 1.1, 7.1**

### Property 3: Decision Application
*For any* approval decision, when applied to the workflow, the system should either continue to the next agent (approve), retry the current agent (reject), or skip the agent (skip)
**Validates: Requirements 1.3, 1.4**

### Property 4: State Persistence
*For any* workflow with a pending approval, if the system restarts, the workflow state and pending approval should be restored correctly
**Validates: Requirements 7.2, 7.3**

### Property 5: Approval History Completeness
*For any* completed workflow, the approval history should contain entries for all approval points that were reached
**Validates: Requirements 8.1, 8.2**

### Property 6: Automation Level Enforcement
*For any* workflow with automation level set to FULL_AUTO, no approval requests should be created
**Validates: Requirements 9.4**

### Property 7: Data Visibility
*For any* synthetic data generation, the data preview and statistics should be included in the approval request data
**Validates: Requirements 2.1, 2.2**

### Property 8: Modification Application
*For any* user modification submitted with an approval, when the agent retries, the modifications should be applied to the state
**Validates: Requirements 2.3, 3.3, 5.3**

### Property 9: Deployment Confirmation
*For any* workflow reaching the deployment agent, an approval request of type DECISION should be created asking whether to deploy
**Validates: Requirements 6.1, 6.4**

### Property 10: Timeout Handling
*For any* approval request with a timeout, if no decision is made within the timeout period, the system should either auto-approve (if configured) or mark the workflow as paused
**Validates: Requirements 7.5**

## Error Handling

### Approval Timeout
- If timeout expires and auto-approve is disabled: Mark workflow as "paused_awaiting_approval"
- If timeout expires and auto-approve is enabled: Automatically approve and continue
- Send notification to user about timeout

### User Disconnection
- Persist approval request in database
- When user reconnects, show pending approval
- No data loss should occur

### Invalid Modifications
- Validate user modifications before applying
- If invalid, show error and allow user to correct
- Don't proceed until valid modifications provided

### Agent Retry Failures
- If agent fails after user rejection and retry: Show error to user
- Allow user to modify parameters again or skip agent
- Limit retries to 3 attempts per agent

## Testing Strategy

### Unit Tests
- Test ApprovalManager create/wait/submit methods
- Test workflow pause/resume logic
- Test approval data preparation for each agent
- Test modification application logic
- Test timeout handling

### Integration Tests
- Test full workflow with approval steps
- Test workflow pause and resume across restarts
- Test WebSocket communication for real-time updates
- Test concurrent approval requests
- Test approval history persistence

### Property-Based Tests
- Test Property 1: Approval creation for required agents
- Test Property 2: Workflow pause consistency
- Test Property 3: Decision application correctness
- Test Property 6: Automation level enforcement
- Test Property 9: Deployment confirmation requirement

### End-to-End Tests
- Test complete workflow with user approvals via UI
- Test switching automation levels mid-workflow
- Test browser disconnect and reconnect
- Test approval timeout scenarios
- Test modification and retry flows

## Implementation Notes

### WebSocket for Real-Time Updates
- Use WebSocket to notify frontend when approval is needed
- Send real-time updates on workflow progress
- Handle reconnection gracefully

### Database Schema Changes
```sql
CREATE TABLE approval_requests (
    approval_id UUID PRIMARY KEY,
    run_id UUID REFERENCES runs(run_id),
    agent_name VARCHAR(100),
    approval_type VARCHAR(50),
    status VARCHAR(50),
    data JSONB,
    options JSONB,
    created_at TIMESTAMP,
    expires_at TIMESTAMP
);

CREATE TABLE approval_decisions (
    decision_id UUID PRIMARY KEY,
    approval_id UUID REFERENCES approval_requests(approval_id),
    action VARCHAR(50),
    modifications JSONB,
    reason TEXT,
    decided_at TIMESTAMP,
    decided_by VARCHAR(100)
);

CREATE INDEX idx_approval_run_status ON approval_requests(run_id, status);
```

### Backward Compatibility
- Add `automation_level` to RunRequest schema with default FULL_AUTO
- Existing runs without approval config should run in FULL_AUTO mode
- Gradually migrate users to interactive mode

### Performance Considerations
- Cache approval requests in Redis for fast access
- Use database triggers to update run status when approval submitted
- Optimize approval data serialization for large datasets (send summaries, not full data)

## Migration Path

### Phase 1: Backend Infrastructure
1. Implement ApprovalManager
2. Add approval tables to database
3. Update workflow orchestrator to support approval steps
4. Add approval endpoints to API

### Phase 2: Agent Integration
1. Update each agent to prepare approval data
2. Configure which agents require approval
3. Implement modification application logic
4. Add approval points to workflow

### Phase 3: Frontend Implementation
1. Create approval modal components
2. Add WebSocket connection for real-time updates
3. Implement approval UI for each agent type
4. Add automation level selector to run creation

### Phase 4: Testing and Rollout
1. Test with internal users
2. Gather feedback and iterate
3. Gradual rollout to all users
4. Monitor adoption and issues
