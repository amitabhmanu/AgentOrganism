class AgentOrganismError(Exception): pass
class ValidationError(AgentOrganismError): pass
class GovernanceError(AgentOrganismError): pass
class CapabilityUnavailableError(AgentOrganismError): pass
