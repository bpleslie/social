from .proposal_generation import score_proposal_generation_case
from .proposal_review_decision import score_proposal_review_decision_case
from .handle_availability_decision import score_handle_availability_decision_case


SCORER_REGISTRY = {
    "proposal_generation": score_proposal_generation_case,
    "proposal_review_decision": score_proposal_review_decision_case,
    "handle_availability_decision": score_handle_availability_decision_case,
}
