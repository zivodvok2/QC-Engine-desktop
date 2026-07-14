import React, { useState } from 'react'
import { X, LogIn, Mail, KeyRound, Loader2, ShieldCheck } from 'lucide-react'
import { useAppStore } from '../../store/appStore'
import { login, verifyOtp, requestPasswordReset, resetPassword } from '../../api/auth'

type Flow = 'login' | 'forgot_password' | 'reset_password'

export function LoginPage() {
  const { loginUser } = useAppStore() // Removed closeLogin as it's not a modal
  const [flow, setFlow] = useState<Flow>('login')

  // Login fields
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')

  // Forgot password fields
  const [forgotEmail, setForgotEmail] = useState('')
  const [resetToken, setResetToken] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [newPassword2, setNewPassword2] = useState('')

  // 2FA OTP step
  const [otpUserId, setOtpUserId] = useState<number | null>(null)
  const [demoOtp, setDemoOtp] = useState('')
  const [isTotp, setIsTotp] = useState(false)
  const [otpCode, setOtpCode] = useState('')

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const res = await login(email.trim().toLowerCase(), password)
      if ('otp_required' in res) {
        setOtpUserId(res.user_id)
        setIsTotp(!!res.is_totp)
        setDemoOtp(res.demo_otp ?? '')
      } else {
        loginUser(res.user, res.token)
      }
    } catch (err) {
      setError((err as Error).message || 'Login failed')
    } finally {
      setLoading(false)
    }
  }

  const handleVerifyOtp = async (e: React.FormEvent) => {
    e.preventDefault()
    if (otpUserId === null) return
    setError('')
    setLoading(true)
    try {
      const res = await verifyOtp(otpUserId, otpCode.trim())
      loginUser(res.user, res.token)
    } catch (err) {
      setError((err as Error).message || 'Invalid code')
    } finally {
      setLoading(false)
    }
  }

  const handleRequestPasswordReset = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setSuccess('')
    setLoading(true)
    try {
      await requestPasswordReset(forgotEmail.trim().toLowerCase())
      setSuccess('If an account with that email exists, a password reset link has been sent.')
    } catch (err) {
      setError((err as Error).message || 'Failed to request password reset.')
    } finally {
      setLoading(false)
    }
  }

  const handleResetPassword = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setSuccess('')
    if (newPassword !== newPassword2) {
      setError('Passwords do not match.')
      return
    }
    if (newPassword.length < 8) {
      setError('Password must be at least 8 characters.')
      return
    }
    setLoading(true)
    try {
      await resetPassword(resetToken, newPassword)
      setSuccess('Password has been reset successfully. You can now log in.')
      setFlow('login')
      setEmail(forgotEmail) // Pre-fill email for convenience
      setPassword('')
    } catch (err) {
      setError((err as Error).message || 'Failed to reset password.')
    } finally {
      setLoading(false)
    }
  }

  const switchFlow = (f: Flow) => {
    setFlow(f)
    setError('')
    setSuccess('')
    setOtpUserId(null) // Reset OTP flow if switching
    setOtpCode('')
    setDemoOtp('')
    setIsTotp(false)
    if (f === 'forgot_password' && email) {
      setForgotEmail(email) // Pre-fill forgot email from login form
    }
  }

  const getHeader = () => {
    if (otpUserId !== null) return { icon: <ShieldCheck size={15} className="text-accent" />, title: 'Two-factor verification' }
    if (flow === 'login') return { icon: <LogIn size={15} className="text-accent" />, title: 'Sign in to Servalab' }
    if (flow === 'forgot_password') return { icon: <Mail size={15} className="text-accent" />, title: 'Forgot password?' }
    if (flow === 'reset_password') return { icon: <KeyRound size={15} className="text-accent" />, title: 'Reset password' }
    return { icon: <LogIn size={15} className="text-accent" />, title: 'Servalab' } // Default
  }

  const { icon, title } = getHeader()

  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-gray-900"> {/* Adjusted for full page */}
      <div className="bg-surface border border-line rounded-xl w-full max-w-sm shadow-2xl">
        {/* Header */}
        <div className="flex items-center justify-between px-5 py-4 border-b border-line">
          <div className="flex items-center gap-2">
            {icon}
            <span className="font-display font-bold text-sm text-tx">
              {title}
            </span>
          </div>
          {/* Removed close button as it's not a modal */}
        </div>

        {otpUserId !== null && (
          <form onSubmit={handleVerifyOtp} className="p-5 space-y-4">
            {isTotp ? (
              <p className="text-xs text-muted">
                Open <span className="font-semibold text-tx">Google Authenticator</span> (or any TOTP app) and enter the 6-digit code for Servalab.
              </p>
            ) : (
              <>
                <p className="text-xs text-muted">
                  Enter the 6-digit code to finish signing in. This is a demo deployment with no email
                  server yet, so the code is shown below instead of being emailed.
                </p>
                <p className="text-xs text-accent bg-accent/10 border border-accent/30 rounded-lg px-3 py-2">
                  Demo code: <span className="font-mono font-bold">{demoOtp}</span>
                </p>
              </>
            )}
            <div>
              <label className="label mb-1 block">Verification code</label>
              <input
                type="text"
                value={otpCode}
                onChange={(e) => setOtpCode(e.target.value)}
                placeholder="000000"
                inputMode="numeric"
                maxLength={6}
                required
                autoFocus
                className="w-full bg-surface2 border border-line rounded-lg px-3 py-2 text-sm text-tx placeholder:text-muted focus:outline-none focus:border-accent transition-colors tracking-widest"
              />
            </div>
            {error && (
              <p className="text-xs text-critical bg-critical/10 border border-critical/30 rounded-lg px-3 py-2">
                {error}
              </p>
            )}
            <button
              type="submit"
              disabled={loading}
              className="w-full btn-primary flex items-center justify-center gap-2"
            >
              {loading ? <Loader2 size={14} className="animate-spin" /> : <ShieldCheck size={14} />}
              {loading ? 'Verifying…' : 'Verify'}
            </button>
            <button
              type="button"
              onClick={() => { setOtpUserId(null); setOtpCode(''); setDemoOtp(''); setIsTotp(false); setError(''); setFlow('login') }}
              className="text-[11px] text-muted text-center w-full underline underline-offset-2"
            >
              Back to sign in
            </button>
          </form>
        )}

        {otpUserId === null && flow === 'login' && (
          <form onSubmit={handleLogin} className="p-5 space-y-4">
            <p className="text-xs text-muted">
              Use your Servalab account to save QC results to projects and access the dashboard.
            </p>
            <div className="space-y-3">
              <div>
                <label className="label mb-1 block">Email</label>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@example.com"
                  required
                  className="w-full bg-surface2 border border-line rounded-lg px-3 py-2 text-sm text-tx placeholder:text-muted focus:outline-none focus:border-accent transition-colors"
                />
              </div>
              <div>
                <div className="flex justify-between items-center mb-1">
                  <label className="label block">Password</label>
                  <button
                    type="button"
                    onClick={() => switchFlow('forgot_password')}
                    className="text-[11px] text-accent hover:underline underline-offset-2"
                  >
                    Forgot password?
                  </button>
                </div>
                <input
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  required
                  className="w-full bg-surface2 border border-line rounded-lg px-3 py-2 text-sm text-tx placeholder:text-muted focus:outline-none focus:border-accent transition-colors"
                />
              </div>
            </div>
            {error && (
              <p className="text-xs text-critical bg-critical/10 border border-critical/30 rounded-lg px-3 py-2">
                {error}
              </p>
            )}
            <button
              type="submit"
              disabled={loading}
              className="w-full btn-primary flex items-center justify-center gap-2"
            >
              {loading ? <Loader2 size={14} className="animate-spin" /> : <LogIn size={14} />}
              {loading ? 'Signing in…' : 'Sign in'}
            </button>
            {/* Removed registration link */}
          </form>
        )}

        {otpUserId === null && flow === 'forgot_password' && (
          <form onSubmit={handleRequestPasswordReset} className="p-5 space-y-4">
            <p className="text-xs text-muted">
              Enter your email address and we'll send you a link to reset your password.
            </p>
            <div>
              <label className="label mb-1 block">Email</label>
              <input
                type="email"
                value={forgotEmail}
                onChange={(e) => setForgotEmail(e.target.value)}
                placeholder="you@example.com"
                required
                autoFocus
                className="w-full bg-surface2 border border-line rounded-lg px-3 py-2 text-sm text-tx placeholder:text-muted focus:outline-none focus:border-accent transition-colors"
              />
            </div>
            {error && (
              <p className="text-xs text-critical bg-critical/10 border border-critical/30 rounded-lg px-3 py-2">
                {error}
              </p>
            )}
            {success && (
              <p className="text-xs text-accent bg-accent/10 border border-accent/30 rounded-lg px-3 py-2">
                {success}
              </p>
            )}
            <button
              type="submit"
              disabled={loading}
              className="w-full btn-primary flex items-center justify-center gap-2"
            >
              {loading ? <Loader2 size={14} className="animate-spin" /> : <Mail size={14} />}
              {loading ? 'Sending link…' : 'Send reset link'}
            </button>
            <button
              type="button"
              onClick={() => switchFlow('login')}
              className="text-[11px] text-muted text-center w-full underline underline-offset-2"
            >
              Back to sign in
            </button>
          </form>
        )}

        {otpUserId === null && flow === 'reset_password' && (
          <form onSubmit={handleResetPassword} className="p-5 space-y-4">
            <p className="text-xs text-muted">
              Enter your new password below.
            </p>
            <input
              type="hidden"
              value={resetToken}
              onChange={(e) => setResetToken(e.target.value)}
            />
            <div>
              <label className="label mb-1 block">New password</label>
              <input
                type="password"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                placeholder="Min. 8 characters"
                required
                autoFocus
                className="w-full bg-surface2 border border-line rounded-lg px-3 py-2 text-sm text-tx placeholder:text-muted focus:outline-none focus:border-accent transition-colors"
              />
            </div>
            <div>
              <label className="label mb-1 block">Confirm new password</label>
              <input
                type="password"
                value={newPassword2}
                onChange={(e) => setNewPassword2(e.target.value)}
                placeholder="••••••••"
                required
                className="w-full bg-surface2 border border-line rounded-lg px-3 py-2 text-sm text-tx placeholder:text-muted focus:outline-none focus:border-accent transition-colors"
              />
            </div>
            {error && (
              <p className="text-xs text-critical bg-critical/10 border border-critical/30 rounded-lg px-3 py-2">
                {error}
              </p>
            )}
            {success && (
              <p className="text-xs text-accent bg-accent/10 border border-accent/30 rounded-lg px-3 py-2">
                {success}
              </p>
            )}
            <button
              type="submit"
              disabled={loading}
              className="w-full btn-primary flex items-center justify-center gap-2"
            >
              {loading ? <Loader2 size={14} className="animate-spin" /> : <KeyRound size={14} />}
              {loading ? 'Resetting password…' : 'Reset password'}
            </button>
            <button
              type="button"
              onClick={() => switchFlow('login')}
              className="text-[11px] text-muted text-center w-full underline underline-offset-2"
            >
              Back to sign in
            </button>
          </form>
        )}
      </div>
    </div>
  )
}
import React, { useState } from 'react'
import { X, LogIn, Mail, KeyRound, Loader2, ShieldCheck } from 'lucide-react'
import { useAppStore } from '../../store/appStore'
import { login, verifyOtp, requestPasswordReset, resetPassword } from '../../api/auth'

type Flow = 'login' | 'forgot_password' | 'reset_password'

export function LoginPage() {
  const { loginUser } = useAppStore() // Removed closeLogin as it's not a modal
  const [flow, setFlow] = useState<Flow>('login')

  // Login fields
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')

  // Forgot password fields
  const [forgotEmail, setForgotEmail] = useState('')
  const [resetToken, setResetToken] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [newPassword2, setNewPassword2] = useState('')

  // 2FA OTP step
  const [otpUserId, setOtpUserId] = useState<number | null>(null)
  const [demoOtp, setDemoOtp] = useState('')
  const [isTotp, setIsTotp] = useState(false)
  const [otpCode, setOtpCode] = useState('')

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const res = await login(email.trim().toLowerCase(), password)
      if ('otp_required' in res) {
        setOtpUserId(res.user_id)
        setIsTotp(!!res.is_totp)
        setDemoOtp(res.demo_otp ?? '')
      } else {
        loginUser(res.user, res.token)
      }
    } catch (err) {
      setError((err as Error).message || 'Login failed')
    } finally {
      setLoading(false)
    }
  }

  const handleVerifyOtp = async (e: React.FormEvent) => {
    e.preventDefault()
    if (otpUserId === null) return
    setError('')
    setLoading(true)
    try {
      const res = await verifyOtp(otpUserId, otpCode.trim())
      loginUser(res.user, res.token)
    } catch (err) {
      setError((err as Error).message || 'Invalid code')
    } finally {
      setLoading(false)
    }
  }

  const handleRequestPasswordReset = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setSuccess('')
    setLoading(true)
    try {
      await requestPasswordReset(forgotEmail.trim().toLowerCase())
      setSuccess('If an account with that email exists, a password reset link has been sent.')
    } catch (err) {
      setError((err as Error).message || 'Failed to request password reset.')
    } finally {
      setLoading(false)
    }
  }

  const handleResetPassword = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setSuccess('')
    if (newPassword !== newPassword2) {
      setError('Passwords do not match.')
      return
    }
    if (newPassword.length < 8) {
      setError('Password must be at least 8 characters.')
      return
    }
    setLoading(true)
    try {
      await resetPassword(resetToken, newPassword)
      setSuccess('Password has been reset successfully. You can now log in.')
      setFlow('login')
      setEmail(forgotEmail) // Pre-fill email for convenience
      setPassword('')
    } catch (err) {
      setError((err as Error).message || 'Failed to reset password.')
    } finally {
      setLoading(false)
    }
  }

  const switchFlow = (f: Flow) => {
    setFlow(f)
    setError('')
    setSuccess('')
    setOtpUserId(null) // Reset OTP flow if switching
    setOtpCode('')
    setDemoOtp('')
    setIsTotp(false)
    if (f === 'forgot_password' && email) {
      setForgotEmail(email) // Pre-fill forgot email from login form
    }
  }

  const getHeader = () => {
    if (otpUserId !== null) return { icon: <ShieldCheck size={15} className="text-accent" />, title: 'Two-factor verification' }
    if (flow === 'login') return { icon: <LogIn size={15} className="text-accent" />, title: 'Sign in to Servalab' }
    if (flow === 'forgot_password') return { icon: <Mail size={15} className="text-accent" />, title: 'Forgot password?' }
    if (flow === 'reset_password') return { icon: <KeyRound size={15} className="text-accent" />, title: 'Reset password' }
    return { icon: <LogIn size={15} className="text-accent" />, title: 'Servalab' } // Default
  }

  const { icon, title } = getHeader()

  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-gray-900"> {/* Adjusted for full page */}
      <div className="bg-surface border border-line rounded-xl w-full max-w-sm shadow-2xl">
        {/* Header */}
        <div className="flex items-center justify-between px-5 py-4 border-b border-line">
          <div className="flex items-center gap-2">
            {icon}
            <span className="font-display font-bold text-sm text-tx">
              {title}
            </span>
          </div>
          {/* Removed close button as it's not a modal */}
        </div>

        {otpUserId !== null && (
          <form onSubmit={handleVerifyOtp} className="p-5 space-y-4">
            {isTotp ? (
              <p className="text-xs text-muted">
                Open <span className="font-semibold text-tx">Google Authenticator</span> (or any TOTP app) and enter the 6-digit code for Servalab.
              </p>
            ) : (
              <>
                <p className="text-xs text-muted">
                  Enter the 6-digit code to finish signing in. This is a demo deployment with no email
                  server yet, so the code is shown below instead of being emailed.
                </p>
                <p className="text-xs text-accent bg-accent/10 border border-accent/30 rounded-lg px-3 py-2">
                  Demo code: <span className="font-mono font-bold">{demoOtp}</span>
                </p>
              </>
            )}
            <div>
              <label className="label mb-1 block">Verification code</label>
              <input
                type="text"
                value={otpCode}
                onChange={(e) => setOtpCode(e.target.value)}
                placeholder="000000"
                inputMode="numeric"
                maxLength={6}
                required
                autoFocus
                className="w-full bg-surface2 border border-line rounded-lg px-3 py-2 text-sm text-tx placeholder:text-muted focus:outline-none focus:border-accent transition-colors tracking-widest"
              />
            </div>
            {error && (
              <p className="text-xs text-critical bg-critical/10 border border-critical/30 rounded-lg px-3 py-2">
                {error}
              </p>
            )}
            <button
              type="submit"
              disabled={loading}
              className="w-full btn-primary flex items-center justify-center gap-2"
            >
              {loading ? <Loader2 size={14} className="animate-spin" /> : <ShieldCheck size={14} />}
              {loading ? 'Verifying…' : 'Verify'}
            </button>
            <button
              type="button"
              onClick={() => { setOtpUserId(null); setOtpCode(''); setDemoOtp(''); setIsTotp(false); setError(''); setFlow('login') }}
              className="text-[11px] text-muted text-center w-full underline underline-offset-2"
            >
              Back to sign in
            </button>
          </form>
        )}

        {otpUserId === null && flow === 'login' && (
          <form onSubmit={handleLogin} className="p-5 space-y-4">
            <p className="text-xs text-muted">
              Use your Servalab account to save QC results to projects and access the dashboard.
            </p>
            <div className="space-y-3">
              <div>
                <label className="label mb-1 block">Email</label>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@example.com"
                  required
                  className="w-full bg-surface2 border border-line rounded-lg px-3 py-2 text-sm text-tx placeholder:text-muted focus:outline-none focus:border-accent transition-colors"
                />
              </div>
              <div>
                <div className="flex justify-between items-center mb-1">
                  <label className="label block">Password</label>
                  <button
                    type="button"
                    onClick={() => switchFlow('forgot_password')}
                    className="text-[11px] text-accent hover:underline underline-offset-2"
                  >
                    Forgot password?
                  </button>
                </div>
                <input
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  required
                  className="w-full bg-surface2 border border-line rounded-lg px-3 py-2 text-sm text-tx placeholder:text-muted focus:outline-none focus:border-accent transition-colors"
                />
              </div>
            </div>
            {error && (
              <p className="text-xs text-critical bg-critical/10 border border-critical/30 rounded-lg px-3 py-2">
                {error}
              </p>
            )}
            <button
              type="submit"
              disabled={loading}
              className="w-full btn-primary flex items-center justify-center gap-2"
            >
              {loading ? <Loader2 size={14} className="animate-spin" /> : <LogIn size={14} />}
              {loading ? 'Signing in…' : 'Sign in'}
            </button>
            {/* Removed registration link */}
          </form>
        )}

        {otpUserId === null && flow === 'forgot_password' && (
          <form onSubmit={handleRequestPasswordReset} className="p-5 space-y-4">
            <p className="text-xs text-muted">
              Enter your email address and we'll send you a link to reset your password.
            </p>
            <div>
              <label className="label mb-1 block">Email</label>
              <input
                type="email"
                value={forgotEmail}
                onChange={(e) => setForgotEmail(e.target.value)}
                placeholder="you@example.com"
                required
                autoFocus
                className="w-full bg-surface2 border border-line rounded-lg px-3 py-2 text-sm text-tx placeholder:text-muted focus:outline-none focus:border-accent transition-colors"
              />
            </div>
            {error && (
              <p className="text-xs text-critical bg-critical/10 border border-critical/30 rounded-lg px-3 py-2">
                {error}
              </p>
            )}
            {success && (
              <p className="text-xs text-accent bg-accent/10 border border-accent/30 rounded-lg px-3 py-2">
                {success}
              </p>
            )}
            <button
              type="submit"
              disabled={loading}
              className="w-full btn-primary flex items-center justify-center gap-2"
            >
              {loading ? <Loader2 size={14} className="animate-spin" /> : <Mail size={14} />}
              {loading ? 'Sending link…' : 'Send reset link'}
            </button>
            <button
              type="button"
              onClick={() => switchFlow('login')}
              className="text-[11px] text-muted text-center w-full underline underline-offset-2"
            >
              Back to sign in
            </button>
          </form>
        )}

        {otpUserId === null && flow === 'reset_password' && (
          <form onSubmit={handleResetPassword} className="p-5 space-y-4">
            <p className="text-xs text-muted">
              Enter your new password below.
            </p>
            <input
              type="hidden"
              value={resetToken}
              onChange={(e) => setResetToken(e.target.value)}
            />
            <div>
              <label className="label mb-1 block">New password</label>
              <input
                type="password"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                placeholder="Min. 8 characters"
                required
                autoFocus
                className="w-full bg-surface2 border border-line rounded-lg px-3 py-2 text-sm text-tx placeholder:text-muted focus:outline-none focus:border-accent transition-colors"
              />
            </div>
            <div>
              <label className="label mb-1 block">Confirm new password</label>
              <input
                type="password"
                value={newPassword2}
                onChange={(e) => setNewPassword2(e.target.value)}
                placeholder="••••••••"
                required
                className="w-full bg-surface2 border border-line rounded-lg px-3 py-2 text-sm text-tx placeholder:text-muted focus:outline-none focus:border-accent transition-colors"
              />
            </div>
            {error && (
              <p className="text-xs text-critical bg-critical/10 border border-critical/30 rounded-lg px-3 py-2">
                {error}
              </p>
            )}
            {success && (
              <p className="text-xs text-accent bg-accent/10 border border-accent/30 rounded-lg px-3 py-2">
                {success}
              </p>
            )}
            <button
              type="submit"
              disabled={loading}
              className="w-full btn-primary flex items-center justify-center gap-2"
            >
              {loading ? <Loader2 size={14} className="animate-spin" /> : <KeyRound size={14} />}
              {loading ? 'Resetting password…' : 'Reset password'}
            </button>
            <button
              type="button"
              onClick={() => switchFlow('login')}
              className="text-[11px] text-muted text-center w-full underline underline-offset-2"
            >
              Back to sign in
            </button>
          </form>
        )}
      </div>
    </div>
  )
}
