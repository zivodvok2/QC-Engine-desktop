import { useQuery } from '@tanstack/react-query'
import { useAppStore } from '../store/appStore'
import { getProjectAssignees } from '../api/dashboard'

const UPLOAD_ROLES = new Set(['admin', 'qc_executive', 'operations_manager', 'qc_officer'])

export function useCanUpload(projectId: number): boolean {
  const { authUser, authToken } = useAppStore()
  const token = authToken ?? ''

  const { data: assignees = [] } = useQuery({
    queryKey: ['dash-assignees', projectId],
    queryFn: () => getProjectAssignees(projectId, token),
    enabled: !!token && !!projectId,
    staleTime: 60_000,
  })

  if (!authUser) return false
  if (UPLOAD_ROLES.has(authUser.role)) return true
  return assignees.some((a: { id: number }) => a.id === authUser.id)
}
