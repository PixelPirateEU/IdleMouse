#include "plugin.h"
#include "idlemonitor.h"

#include <qqml.h>

void IdleMousePlugin::registerTypes(const char *uri)
{
    qmlRegisterType<IdleMonitor>(uri, 1, 0, "IdleMonitor");
}
