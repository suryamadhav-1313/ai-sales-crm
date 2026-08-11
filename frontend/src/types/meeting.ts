export interface Meeting {
  id: string
  title: string
  description?: string
  type: MeetingType
  startTime: string
  endTime: string
  location?: string
  meetingLink?: string
  status: MeetingStatus
  organizerId: string
  organizerName: string
  attendees: MeetingAttendee[]
  relatedToType?: 'customer' | 'deal' | 'company' | 'lead'
  relatedToId?: string
  notes?: string
  workspaceId: string
  createdAt: string
  updatedAt: string
}

export type MeetingType = 'call' | 'video' | 'in_person' | 'demo'

export type MeetingStatus = 'scheduled' | 'in_progress' | 'completed' | 'cancelled'

export interface MeetingAttendee {
  id: string
  userId: string
  name: string
  email: string
  status: 'pending' | 'accepted' | 'declined'
}

export interface CreateMeetingRequest {
  title: string
  description?: string
  type: MeetingType
  startTime: string
  endTime: string
  location?: string
  meetingLink?: string
  attendeeIds: string[]
  relatedToType?: 'customer' | 'deal' | 'company' | 'lead'
  relatedToId?: string
}

export type UpdateMeetingRequest = Partial<CreateMeetingRequest> & {
  status?: MeetingStatus
}
