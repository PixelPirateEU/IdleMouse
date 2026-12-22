#pragma once

#include <QObject>
#include <QTimer>

class IdleMonitor : public QObject
{
    Q_OBJECT

    Q_PROPERTY(int timeoutSeconds READ timeoutSeconds WRITE setTimeoutSeconds NOTIFY timeoutSecondsChanged)
    Q_PROPERTY(bool enabled READ enabled WRITE setEnabled NOTIFY enabledChanged)
    Q_PROPERTY(bool idle READ idle NOTIFY idleChanged)
    Q_PROPERTY(int idleElapsedSeconds READ idleElapsedSeconds NOTIFY idleElapsedSecondsChanged)
    Q_PROPERTY(bool available READ available CONSTANT)

public:
    explicit IdleMonitor(QObject *parent = nullptr);
    ~IdleMonitor() override;

    int timeoutSeconds() const;
    void setTimeoutSeconds(int seconds);

    bool enabled() const;
    void setEnabled(bool enabled);

    bool idle() const;
    int idleElapsedSeconds() const;
    bool available() const;

    Q_INVOKABLE void simulateIdleForTesting(bool isIdle);

Q_SIGNALS:
    void timeoutSecondsChanged();
    void enabledChanged();
    void idleChanged();
    void idleElapsedSecondsChanged();
    void resumedFromIdle();

private Q_SLOTS:
    void onTimeoutReached(int id, int msec);
    void onResumingFromIdle();
    void onElapsedTick();

private:
    void updateRegistration();
    void unregisterTimeout();
    void setIdleState(bool isIdle, bool emitResumeSignal);

    int m_timeoutSeconds = 60;
    bool m_enabled = true;
    bool m_idle = false;
    int m_idleElapsedSeconds = 0;
    int m_timeoutId = -1;
    bool m_available = false;
    QTimer m_elapsedTimer;
};
