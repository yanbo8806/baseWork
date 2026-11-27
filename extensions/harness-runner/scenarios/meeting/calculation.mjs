/** Meeting departure calculator. All inputs use minutes or local HH:mm; no map API is called. */
export function departureTime(meetingTime, travelMinutes, bufferMinutes) {
  const [hours, minutes] = meetingTime.split(':').map(Number)
  const total = hours * 60 + minutes - travelMinutes + bufferMinutes
  return { dayOffset: 0, time: String(Math.floor(total / 60)).padStart(2, '0') + ':' + String(total % 60).padStart(2, '0') }
}
