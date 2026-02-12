// Book types
export interface Book {
  id: string;
  title: string;
  author: string | null;
  file_path: string;
  file_type: 'pdf' | 'epub';
  total_pages: number | null;
  processing_status: ProcessingStatus;
  created_at: string;
  updated_at: string;
}

export type ProcessingStatus =
  | 'pending'
  | 'processing'
  | 'extracting_framework'
  | 'completed'
  | 'failed';

export interface BookListItem {
  id: string;
  title: string;
  author: string | null;
  file_type: 'pdf' | 'epub';
  processing_status: ProcessingStatus;
  created_at: string;
}

// Framework types
export interface CentralThesis {
  statement: string;
  confidence: number;
  supporting_chapters: string[];
}

export interface KeyArgument {
  id: string;
  claim: string;
  evidence_summary: string;
  strength: 'strong' | 'moderate' | 'weak';
  page_references: number[];
  counterarguments: string[];
}

export interface Heuristic {
  name: string;
  description: string;
  application: string;
}

export interface PhilosophicalPositions {
  epistemology?: string;
  ethics?: string;
  metaphysics?: string;
  political_philosophy?: string;
}

export interface WorldviewAssumption {
  assumption: string;
  explicit: boolean;
  implications: string;
}

export interface Tension {
  tension: string;
  locations: string[];
}

export interface KeyTerm {
  term: string;
  definition: string;
  significance: string;
}

export interface IntellectualFramework {
  id: string;
  book_id: string;
  central_thesis: CentralThesis;
  key_arguments: KeyArgument[];
  heuristics?: Heuristic[];
  philosophical_positions?: PhilosophicalPositions;
  worldview_assumptions?: WorldviewAssumption[];
  unique_contributions?: string[];
  tensions_contradictions?: Tension[];
  intellectual_lineage?: {
    influences?: string[];
    tradition?: string;
  };
  key_vocabulary?: KeyTerm[];
  created_at: string;
}

// Conversation types
export interface Conversation {
  id: string;
  book_id: string;
  title: string | null;
  active_branch_id: string | null;
  created_at: string;
}

export interface Branch {
  id: string;
  conversation_id: string;
  parent_branch_id: string | null;
  branch_point_message_id: string | null;
  name: string | null;
  created_at: string;
}

export interface ConversationWithBranches extends Conversation {
  branches: Branch[];
}

// Message types
export interface RetrievedChunk {
  chunk_id: string;
  content: string;
  page_number: number | null;
  chapter_title: string | null;
  relevance_score: number;
  raptor_level: number;
}

export interface Message {
  id: string;
  conversation_id: string;
  branch_id: string;
  role: 'user' | 'assistant';
  content: string;
  retrieved_chunks?: RetrievedChunk[];
  framework_context_used?: Record<string, unknown>;
  created_at: string;
}

// Chat types
export interface ChatRequest {
  content: string;
  branch_id?: string;
}

export interface ChatResponse {
  message_id: string;
  conversation_id: string;
  branch_id: string;
  role: 'assistant';
  content: string;
  retrieved_chunks: RetrievedChunk[];
  framework_context_used: Record<string, unknown> | null;
  created_at: string;
}

// Stream event types
export interface StreamSourcesEvent {
  type: 'sources';
  chunks: RetrievedChunk[];
}

export interface StreamContentEvent {
  type: 'content';
  content: string;
}

export interface StreamDoneEvent {
  type: 'done';
  message_id: string;
}

export interface StreamErrorEvent {
  type: 'error';
  error: string;
}

export type StreamEvent =
  | StreamSourcesEvent
  | StreamContentEvent
  | StreamDoneEvent
  | StreamErrorEvent;
