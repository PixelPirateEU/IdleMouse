#include "idlemonitor.h"

#include <KIdleTime>
#include <algorithm>

IdleMonitor::IdleMonitor(QObject *parent)
    : QObject(parent)
{
    m_elapsedTimer.setInterval(1000);
    m_elapsedTimer.setSingleShot(false);
    connect(&m_elapsedTimer, &QTimer::timeout, this, &IdleMonitor::onElapsedTick);

    KIdleTime *idleTime = KIdleTime::instance();
    if (idleTime != nullptr) {
        m_available = true;
        connect(idleTime,
                QOverload<int, int>::of(&KIdleTime::timeoutReached),
                this,
                &IdleMonitor::onTimeoutReached);
        connect(idleTime,
                &KIdleTime::resumingFromIdle,
                this,
                &IdleMonitor::onResumingFromIdle);
        updateRegistration();
    }
}

IdleMonitor::~IdleMonitor()
{
    m_elapsedTimer.stop();
    if (KIdleTime *idleTime = KIdleTime::instance()) {
        disconnect(idleTime, nullptr, this, nullptr);
    }
    unregisterTimeout();
}

int IdleMonitor::timeoutSeconds() const
{
    return m_timeoutSeconds;
}

void IdleMonitor::setTimeoutSeconds(int seconds)
{
    const int clamped = std::clamp(seconds, 1, 86400);
    if (m_timeoutSeconds == clamped) {
        return;
    }
    m_timeoutSeconds = clamped;
    Q_EMIT timeoutSecondsChanged();
    updateRegistration();
}

bool IdleMonitor::enabled() const
{
    return m_enabled;
}

void IdleMonitor::setEnabled(bool enabled)
{
    if (m_enabled == enabled) {
        return;
    }
    m_enabled = enabled;
    Q_EMIT enabledChanged();
    if (!m_enabled && m_idle) {
        setIdleState(false, false);
    }
    updateRegistration();
}

bool IdleMonitor::idle() const
{
    return m_idle;
}

int IdleMonitor::idleElapsedSeconds() const
{
    return m_idleElapsedSeconds;
}

bool IdleMonitor::available() const
{
    return m_available;
}

void IdleMonitor::simulateIdleForTesting(bool isIdle)
{
    if (isIdle) {
        setIdleState(true, false);
    } else {
        setIdleState(false, m_idle);
    }
}

void IdleMonitor::onTimeoutReached(int id, int /*msec*/)
{
    if (!m_enabled || id != m_timeoutId) {
        return;
    }

    setIdleState(true, false);

    if (KIdleTime *idleTime = KIdleTime::instance()) {
        idleTime->catchNextResumeEvent();
    }
}

void IdleMonitor::onResumingFromIdle()
{
    if (!m_idle) {
        return;
    }
    setIdleState(false, true);
}

void IdleMonitor::onElapsedTick()
{
    if (!m_idle) {
        m_elapsedTimer.stop();
        return;
    }
    ++m_idleElapsedSeconds;
    Q_EMIT idleElapsedSecondsChanged();
}

void IdleMonitor::updateRegistration()
{
    unregisterTimeout();

    if (!m_available || !m_enabled) {
        return;
    }

    if (KIdleTime *idleTime = KIdleTime::instance()) {
        m_timeoutId = idleTime->addIdleTimeout(m_timeoutSeconds * 1000);
    }
}

void IdleMonitor::unregisterTimeout()
{
    if (m_timeoutId == -1) {
        return;
    }

    if (KIdleTime *idleTime = KIdleTime::instance()) {
        idleTime->removeIdleTimeout(m_timeoutId);
    }
    m_timeoutId = -1;
}

void IdleMonitor::setIdleState(bool isIdle, bool emitResumeSignal)
{
    const bool changed = (m_idle != isIdle);
    m_idle = isIdle;

    if (m_idle) {
        m_idleElapsedSeconds = m_timeoutSeconds;
        Q_EMIT idleElapsedSecondsChanged();
        m_elapsedTimer.start();
    } else {
        m_elapsedTimer.stop();
        if (m_idleElapsedSeconds != 0) {
            m_idleElapsedSeconds = 0;
            Q_EMIT idleElapsedSecondsChanged();
        }
    }

    if (changed) {
        Q_EMIT idleChanged();
    }

    if (!m_idle && emitResumeSignal) {
        Q_EMIT resumedFromIdle();
    }
}
