import { useAuthStore } from '~/stores/auth'

interface ApiOptions {
  headers?: Record<string, string>
  params?: Record<string, any>
}

export const useApi = () => {
  const config = useRuntimeConfig()
  const baseUrl = config.public.apiBase

  const getHeaders = (options?: ApiOptions): Record<string, string> => {
    const authStore = useAuthStore()
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      ...options?.headers
    }

    if (authStore.accessToken) {
      headers['Authorization'] = `Bearer ${authStore.accessToken}`
    }

    return headers
  }

  const handleResponse = async (response: Response) => {
    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Произошла ошибка' }))
      throw new Error(error.detail || `HTTP ${response.status}`)
    }
    return response.json()
  }

  const request = async <T>(
    endpoint: string,
    method: string = 'GET',
    data?: any,
    options?: ApiOptions
  ): Promise<T> => {
    const url = new URL(endpoint, baseUrl)
    
    if (options?.params) {
      Object.entries(options.params).forEach(([key, value]) => {
        if (value !== undefined && value !== null) {
          url.searchParams.append(key, String(value))
        }
      })
    }

    const response = await fetch(url.toString(), {
      method,
      headers: getHeaders(options),
      body: data ? JSON.stringify(data) : undefined
    })

    return handleResponse(response) as Promise<T>
  }

  const get = <T>(endpoint: string, options?: ApiOptions): Promise<T> => {
    return request<T>(endpoint, 'GET', undefined, options)
  }

  const post = <T>(endpoint: string, data?: any, options?: ApiOptions): Promise<T> => {
    return request<T>(endpoint, 'POST', data, options)
  }

  const put = <T>(endpoint: string, data?: any, options?: ApiOptions): Promise<T> => {
    return request<T>(endpoint, 'PUT', data, options)
  }

  const patch = <T>(endpoint: string, data?: any, options?: ApiOptions): Promise<T> => {
    return request<T>(endpoint, 'PATCH', data, options)
  }

  const delete_ = <T>(endpoint: string, options?: ApiOptions): Promise<T> => {
    return request<T>(endpoint, 'DELETE', undefined, options)
  }

  return {
    get,
    post,
    put,
    patch,
    delete: delete_,
    request
  }
}
