package online.slavok.frames.commands.api

//? if >=1.22 {
/*import net.minecraft.commands.CommandSourceStack as ServerCommandSource
import net.minecraft.server.permissions.Permissions
import java.util.function.Predicate

// Minecraft 26 replaced integer operator levels with named command permissions,
// and fabric-permissions-api isn't published for 26+ yet, so gate on the vanilla
// command permission matching the requested operator level.
object Permission {
    fun require(permission: String, defaultRequiredLevel: Int): Predicate<ServerCommandSource> {
        val required = when {
            defaultRequiredLevel >= 4 -> Permissions.COMMANDS_OWNER
            defaultRequiredLevel == 3 -> Permissions.COMMANDS_ADMIN
            defaultRequiredLevel == 2 -> Permissions.COMMANDS_GAMEMASTER
            else -> Permissions.COMMANDS_MODERATOR
        }
        return Predicate { source -> source.permissions().hasPermission(required) }
    }
}*/
//?} else {
import net.fabricmc.loader.api.FabricLoader
import net.minecraft.server.command.ServerCommandSource
import java.util.*
import java.util.function.Predicate
//? if >=1.21.11 {
/*import net.minecraft.command.DefaultPermissions*/
//?}


object Permission {
    // What decides the command when no permission provider is installed, or when one is
    // installed but has nothing to say about this node.
    //
    // 1.21.11 shipped the named-permission overhaul a full release early: integer
    // operator levels are gone from command sources and ServerCommandSource
    // #hasPermissionLevel with them. Calling it on 1.21.11 throws NoSuchMethodError
    // while the command tree is being built for a joining player, which kills the
    // server tick loop. This is the only place in the mod that has to know.
    private fun vanilla(defaultRequiredLevel: Int): Predicate<ServerCommandSource> {
        //? if >=1.21.11 {
        /*val required = when {
            defaultRequiredLevel >= 4 -> DefaultPermissions.OWNERS
            defaultRequiredLevel == 3 -> DefaultPermissions.ADMINS
            defaultRequiredLevel == 2 -> DefaultPermissions.GAMEMASTERS
            else -> DefaultPermissions.MODERATORS
        }
        return Predicate<ServerCommandSource> { source -> source.permissions.hasPermission(required) }*/
        //?} else {
        return Predicate<ServerCommandSource> { source -> source.hasPermissionLevel(defaultRequiredLevel) }
        //?}
    }

    fun require(permission: String, defaultRequiredLevel: Int): Predicate<ServerCommandSource> {
        Objects.requireNonNull(permission, "permission")
        val fallback = vanilla(defaultRequiredLevel)
        // fabric-permissions-api is a suggests, not a depends — with no provider there
        // is nobody to ask, so go straight to the vanilla check.
        if (!FabricLoader.getInstance().isModLoaded("fabric-permissions-api-v0")) return fallback
        return Predicate<ServerCommandSource> { source ->
            SafePermissionApi.check(source, permission, fallback)
        }
    }
}
//?}
