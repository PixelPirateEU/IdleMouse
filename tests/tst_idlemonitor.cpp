#include <QSignalSpy>
#include <QtTest>

#include "idlemonitor.h"
#include <KIdleTime>

class TestIdleMonitor : public QObject
{
    Q_OBJECT

private Q_SLOTS:
    void testDefaultsAndClamping()
    {
        IdleMonitor monitor;
        QCOMPARE(monitor.timeoutSeconds(), 60);
        QCOMPARE(monitor.enabled(), true);
        QCOMPARE(monitor.idle(), false);
        QCOMPARE(monitor.idleElapsedSeconds(), 0);
        QCOMPARE(monitor.available(), true);

        QSignalSpy spy(&monitor, &IdleMonitor::timeoutSecondsChanged);
        monitor.setTimeoutSeconds(0);
        QCOMPARE(monitor.timeoutSeconds(), 1);
        QCOMPARE(spy.count(), 1);

        monitor.setTimeoutSeconds(-50);
        QCOMPARE(monitor.timeoutSeconds(), 1);
        QCOMPARE(spy.count(), 1);

        monitor.setTimeoutSeconds(120);
        QCOMPARE(monitor.timeoutSeconds(), 120);
        QCOMPARE(spy.count(), 2);
    }

    void testRegistersAndCleansUpOwnTimeoutOnly()
    {
        KIdleTime *idleTime = KIdleTime::instance();
        QVERIFY(idleTime != nullptr);

        // Register an unrelated timeout simulating another plasmashell component
        const int foreignId = idleTime->addIdleTimeout(999000);
        QVERIFY(idleTime->idleTimeouts().contains(foreignId));

        {
            IdleMonitor monitor;
            monitor.setTimeoutSeconds(42);
            const auto timeouts = idleTime->idleTimeouts();
            QVERIFY(timeouts.contains(foreignId));
            QVERIFY(timeouts.values().contains(42000));
        }

        // After IdleMonitor destruction, our timeout must be gone while foreignId remains intact
        const auto afterTimeouts = idleTime->idleTimeouts();
        QVERIFY(afterTimeouts.contains(foreignId));
        QVERIFY(!afterTimeouts.values().contains(42000));

        idleTime->removeIdleTimeout(foreignId);
    }

    void testEnableDisableAndSimulatedResume()
    {
        IdleMonitor monitor;
        QSignalSpy idleSpy(&monitor, &IdleMonitor::idleChanged);
        QSignalSpy resumeSpy(&monitor, &IdleMonitor::resumedFromIdle);

        monitor.simulateIdleForTesting(true);
        QCOMPARE(monitor.idle(), true);
        QCOMPARE(idleSpy.count(), 1);
        QCOMPARE(resumeSpy.count(), 0);

        monitor.simulateIdleForTesting(false);
        QCOMPARE(monitor.idle(), false);
        QCOMPARE(idleSpy.count(), 2);
        QCOMPARE(resumeSpy.count(), 1);

        // Disabling while idle clears idle state cleanly without emitting resumedFromIdle
        monitor.simulateIdleForTesting(true);
        monitor.setEnabled(false);
        QCOMPARE(monitor.idle(), false);
        QCOMPARE(resumeSpy.count(), 1);
    }
};

QTEST_MAIN(TestIdleMonitor)
#include "tst_idlemonitor.moc"
