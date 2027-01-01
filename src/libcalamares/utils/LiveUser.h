/* SPDX-License-Identifier: GPL-3.0-or-later */
#ifndef UTILS_LIVEUSER_H
#define UTILS_LIVEUSER_H

#include <QProcess>
#include <QString>
#include <QStringList>

#include <pwd.h>

namespace Calamares
{
/** @brief Runs @p command in the session of the user who started Calamares with pkexec
 *
 * Calamares runs as root, so it cannot change that user's desktop (or
 * open a web browser) by itself. Returns false if Calamares was not
 * started with pkexec, or if the command fails.
 */
inline bool
runAsLiveUser( const QStringList& command )
{
    bool ok = false;
    const uint uid = qEnvironmentVariable( "PKEXEC_UID" ).toUInt( &ok );
    const passwd* user = ( ok && uid != 0 ) ? getpwuid( uid ) : nullptr;
    if ( !user )
    {
        return false;
    }

    QStringList args { QStringLiteral( "--user" ),
                       QStringLiteral( "--machine=%1@" ).arg( QString::fromLocal8Bit( user->pw_name ) ),
                       QStringLiteral( "--collect" ),
                       QStringLiteral( "--quiet" ),
                       QStringLiteral( "--wait" ),
                       QStringLiteral( "--" ) };
    return QProcess::execute( QStringLiteral( "systemd-run" ), args + command ) == 0;
}
}  // namespace Calamares

#endif
