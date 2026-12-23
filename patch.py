import re,sys
B=sys.argv[1]+'/V2rayNG/app/src/main/java/com/v2ray/ang/ui/mobile/'
def rd(f): return open(B+f,encoding='utf-8').read()
def wr(f,s): open(B+f,'w',encoding='utf-8').write(s)
def sub(s,old,new):
    assert old in s,'missing: '+old
    return s.replace(old,new,1)
def imports(s,names):
    return re.sub(r'(?m)^(package .*\n)',lambda m:m[1]+''.join(f'\nimport {n}' for n in names.split() if f'import {n}\n' not in s),s,count=1)

# 1) theme: always dark, red accent, crow background
s=rd('compose/Theme.kt')
a=s.index('private val DarkColor');z=s.index('// Semantic Colors')
d=s[a:z]
for k,v in dict(primary='FFFF453A',onPrimary='FFFFFFFF',primaryContainer='FF5C0F18',onPrimaryContainer='FFFFFFFF',secondary='FFFF6961',background='00000000',onBackground='FFFFFFFF',surface='FF0E0C11',onSurface='FFFFFFFF',onSurfaceVariant='FFA1A1A8',surfaceContainerLow='FF17151B',surfaceContainer='E61E1C22',surfaceContainerHigh='F227252C',outlineVariant='33FFFFFF',surfaceTint='FFFF453A').items():
    d,n=re.subn(rf'(?m)^(\s+{k} = )Color\(0x\w+\)',rf'\g<1>Color(0x{v})',d);assert n==1,k
s=s[:a]+d+s[z:]
s=sub(s,'darkTheme: Boolean = resolveDarkTheme(),','darkTheme: Boolean = true,')
s=sub(s,'dynamicColor && Build.VERSION.SDK_INT','false && dynamicColor && Build.VERSION.SDK_INT')
s=sub(s,'Box(modifier = Modifier.fillMaxSize()) {','Box(modifier = Modifier.fillMaxSize().crowBackground()) {')
s+='''
private const val FLY = "M8 70L30 62C34 52 50 50 60 60C68 64 76 66 84 68C86 44 100 22 130 4L126 18L144 8L134 26L154 20L138 38L156 36L134 52L148 54C136 64 128 70 122 74C134 76 146 78 156 80L192 76L182 86L196 94L178 94L186 106L150 96C134 102 116 106 98 104C76 102 60 92 48 80C42 76 36 76 32 74Z"

// Drawn once per size and cached, so scrolling stays cheap.
private fun Modifier.crowBackground(): Modifier = drawWithCache {
    val crow = PathParser().parsePathString(FLY).toPath()
    val glow = Brush.radialGradient(
        listOf(Color(0x99E0182D), Color(0x447A0A18), Color.Transparent),
        center = Offset(size.width / 2, size.height * 0.28f),
        radius = size.width * 0.8f
    )
    val u = size.width / 390f
    val spots = listOf(floatArrayOf(20f, 150f, .5f), floatArrayOf(290f, 110f, .4f), floatArrayOf(300f, 360f, .5f),
        floatArrayOf(15f, 450f, .3f), floatArrayOf(160f, 70f, .2f), floatArrayOf(120f, 640f, .8f))
    onDrawBehind {
        drawRect(Color(0xFF08080C))
        drawRect(glow)
        spots.forEach { p ->
            withTransform({
                translate(p[0] * u, p[1] * u)
                scale(p[2] * u, p[2] * u, pivot = Offset.Zero)
            }) { drawPath(crow, Color.Black) }
        }
    }
}
'''
s+='''
// Liquid Glass look: tinted translucent fill with a bright top edge. No live blur, so lists stay smooth.
fun Modifier.glass(shape: Shape): Modifier = clip(shape)
    .background(Brush.verticalGradient(listOf(Color(0xCC3A3641), Color(0xB81A181F))))
    .border(1.dp, Brush.verticalGradient(listOf(Color(0x73FFFFFF), Color(0x12FFFFFF), Color(0x30FFFFFF))), shape)
'''
s=imports(s,'androidx.compose.ui.draw.clip androidx.compose.foundation.background androidx.compose.foundation.border androidx.compose.ui.graphics.Shape androidx.compose.ui.unit.dp androidx.compose.ui.draw.drawWithCache androidx.compose.ui.geometry.Offset androidx.compose.ui.graphics.Brush androidx.compose.ui.graphics.drawscope.withTransform androidx.compose.ui.graphics.vector.PathParser')
wr('compose/Theme.kt',s)

# 2) iOS style connect card + tab bar
s=rd('main/component/MainBottomBar.kt')
i=s.index('/**\n * Connection status bar')
s=s[:i]+'''@Composable
fun MainBottomBar(
    displayText: String,
    isRunning: Boolean,
    isDarkTheme: Boolean,
    onAction: (MainAction) -> Unit,
    modifier: Modifier = Modifier,
    onNavigate: (MainDestination) -> Unit = {}
) {
    Column(
        modifier = modifier
            .widthIn(max = 480.dp)
            .fillMaxWidth()
            .windowInsetsPadding(WindowInsets.navigationBars)
            .padding(horizontal = 16.dp, vertical = 8.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .glass(RoundedCornerShape(30.dp))
                .clickable { onAction(MainAction.TestCurrentServer) }
                .padding(horizontal = 20.dp, vertical = 16.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column(Modifier.weight(1f).padding(end = 12.dp)) {
                Text(if (isRunning) "متصل" else "قطع", style = MaterialTheme.typography.headlineSmall)
                Text(displayText, style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 2, overflow = TextOverflow.Ellipsis)
            }
            val label = stringResource(if (isRunning) R.string.acc_stop else R.string.acc_start)
            Switch(
                checked = isRunning,
                onCheckedChange = { onAction(MainAction.ToggleService) },
                modifier = Modifier.scale(1.3f).semantics { contentDescription = label },
                colors = SwitchDefaults.colors(
                    checkedThumbColor = Color.White, checkedTrackColor = Color(0xFFD7192A),
                    uncheckedThumbColor = Color.White, uncheckedTrackColor = Color(0xFF48484F),
                    uncheckedBorderColor = Color.Transparent)
            )
        }
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .glass(CircleShape)
                .padding(6.dp)
        ) {
            listOf<Pair<Int, MainDestination?>>(
                R.drawable.ic_play_24dp to null,
                MainDestination.Subscriptions.iconRes to MainDestination.Subscriptions,
                MainDestination.Settings.iconRes to MainDestination.Settings
            ).forEach { (icon, target) ->
                val title = if (target == null) "خانه" else stringResource(target.labelRes)
                val tint = if (target == null) Color(0xFFFF453A) else Color(0xFFA1A1A8)
                Column(
                    modifier = Modifier.weight(1f).clip(CircleShape)
                        .background(if (target == null) Color(0x26FFFFFF) else Color.Transparent)
                        .clickable { if (target != null) onNavigate(target) }
                        .padding(vertical = 8.dp),
                    horizontalAlignment = Alignment.CenterHorizontally
                ) {
                    Icon(painterResource(icon), contentDescription = null, tint = tint)
                    Text(title, color = tint, style = MaterialTheme.typography.labelSmall, maxLines = 1)
                }
            }
        }
    }
}
'''
s=imports(s,' '.join('androidx.compose.'+x for x in 'foundation.layout.Arrangement foundation.layout.Column foundation.layout.Row foundation.shape.RoundedCornerShape material3.Switch material3.SwitchDefaults ui.draw.scale ui.draw.clip foundation.background foundation.clickable'.split()+['foundation.shape.CircleShape']))
wr('main/component/MainBottomBar.kt',imports(s,'com.v2ray.ang.ui.mobile.compose.glass'))
s=rd('main/component/MainScreen.kt')
s=sub(s,'onAction = onAction,\n                    modifier = Modifier\n                        .align(Alignment.BottomCenter)','onAction = onAction,\n                    onNavigate = onNavigate,\n                    modifier = Modifier\n                        .align(Alignment.BottomCenter)')
wr('main/component/MainScreen.kt',s)

# 3) rounded server cards and settings rows
card='.padding(horizontal = 12.dp, vertical = 4.dp)\n            .glass(RoundedCornerShape(24.dp))'
s=rd('main/component/MainServerPager.kt')
i=s.index('private fun ServerListItem(')
s=s[:i]+sub(s[i:],'.fillMaxWidth()\n            .height(IntrinsicSize.Min)','.fillMaxWidth()\n            '+card+'\n            .height(IntrinsicSize.Min)')
wr('main/component/MainServerPager.kt',imports(s,'androidx.compose.foundation.shape.RoundedCornerShape com.v2ray.ang.ui.mobile.compose.glass'))
s=rd('compose/SettingsItem.kt')
i=s.index('private fun SettingsItemRow(')
s=s[:i]+sub(s[i:],'.fillMaxWidth()\n            .then(','.fillMaxWidth()\n            '+card+'\n            .then(')
wr('compose/SettingsItem.kt',imports(s,'androidx.compose.foundation.background androidx.compose.ui.draw.clip androidx.compose.foundation.shape.RoundedCornerShape com.v2ray.ang.ui.mobile.compose.glass'))

# 4) remove upstream ad and update links
s=rd('main/component/MainDrawer.kt')
s=sub(s,'    MainDestination.Promotion,\n','')
s=sub(s,'    MainDestination.CheckUpdate,\n','')
wr('main/component/MainDrawer.kt',s)
print('KarasuNet design applied')

# 5) WireGuard as its own category
P='main/component/MainServerPager.kt'
s=rd(P)
s=sub(s,'rows = groupState.rows,','''rows = if (serverType == 0) groupState.rows else groupState.rows.filter {
            (it.profile.configType == com.v2ray.ang.enums.EConfigType.WIREGUARD) == (serverType == 2)
        },''')
s=sub(s,'canReorder = canReorder,\n','canReorder = canReorder && serverType == 0,\n')
s+='''
private var serverType by androidx.compose.runtime.mutableIntStateOf(0)

@Composable
internal fun ServerTypeBar() {
    androidx.compose.foundation.layout.Row(
        Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 6.dp).glass(CircleShape).padding(4.dp)
    ) {
        listOf("همه", "V2Ray", "WireGuard").forEachIndexed { i, title ->
            Box(
                Modifier.weight(1f).clip(CircleShape)
                    .background(if (serverType == i) MaterialTheme.colorScheme.primary.copy(alpha = 0.35f) else androidx.compose.ui.graphics.Color.Transparent)
                    .clickable { serverType = i }
                    .padding(vertical = 8.dp),
                contentAlignment = Alignment.Center
            ) { Text(title, style = MaterialTheme.typography.labelLarge) }
        }
    }
}
'''
wr(P,imports(s,'androidx.compose.runtime.getValue androidx.compose.runtime.setValue'))
M='main/component/MainScreen.kt'
s=rd(M)
s=sub(s,'if (groups.size > 1) {','ServerTypeBar()\n                        if (groups.size > 1) {')
wr(M,s)
print('WireGuard category added')

# 6) no hardcoded Persian in other languages; V2Ray / WireGuard only; .conf upload
B_F='main/component/MainBottomBar.kt'
s=rd(B_F)
s=sub(s,'    Column(\n        modifier = modifier','    val fa = androidx.compose.ui.platform.LocalConfiguration.current.locales[0].language == "fa"\n    Column(\n        modifier = modifier')
s=sub(s,'if (isRunning) "متصل" else "قطع"','if (isRunning) (if (fa) "متصل" else "Connected") else (if (fa) "قطع" else "Disconnected")')
s=sub(s,'if (target == null) "خانه"','if (target == null) (if (fa) "خانه" else "Home")')
wr(B_F,s)
s=rd(P)
s=sub(s,'private var serverType by','internal var serverType by')
s=sub(s,'listOf("همه", "V2Ray", "WireGuard")','listOf("V2Ray", "WireGuard")')
a=s.index('rows = if (serverType == 0)'); z=s.index('selectedGuid = selectedGuid,',a)
s=s[:a]+'rows = groupState.rows.filter { it.profile.configType != com.v2ray.ang.enums.EConfigType.WIREGUARD },\n        '+s[z:]
wr(P,s)
s=rd(M)
s=sub(s,'ServerTypeBar()\n                        if (groups.size > 1) {','''ServerTypeBar()
                        if (serverType == 1) {
                            WireGuardPage(selectedGuid, bottomBarHeight, onAction)
                        } else {
                        if (groups.size > 1) {''')
i=s.index('MainBottomBar(\n                    displayText')
j=s.rindex('}',0,s.rindex('}',0,i))
s=s[:j]+'}\n                    '+s[j:]
wr(M,s)
wr('main/component/WireGuardPage.kt','''package com.v2ray.ang.ui.mobile.main.component

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import com.v2ray.ang.enums.EConfigType
import com.v2ray.ang.handler.AngConfigManager
import com.v2ray.ang.handler.MmkvManager
import com.v2ray.ang.ui.mobile.compose.glass
import com.v2ray.ang.ui.mobile.main.MainAction

private fun loadWireGuard() = MmkvManager.decodeAllServerList().distinct().mapNotNull { id ->
    MmkvManager.decodeServerConfig(id)?.takeIf { it.configType == EConfigType.WIREGUARD }?.let { id to it.remarks }
}

@Composable
internal fun WireGuardPage(selectedGuid: String?, bottom: Dp, onAction: (MainAction) -> Unit) {
    val context = LocalContext.current
    val fa = LocalConfiguration.current.locales[0].language == "fa"
    var list by remember { mutableStateOf(loadWireGuard()) }
    var failed by remember { mutableStateOf(false) }
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) {
            failed = try {
                val text = context.contentResolver.openInputStream(uri)?.bufferedReader()?.use { it.readText() }
                AngConfigManager.importBatchConfig(text, "", true).first <= 0
            } catch (e: Exception) {
                true
            }
            list = loadWireGuard()
            onAction(MainAction.RefreshGroups)
        }
    }
    LazyColumn(
        modifier = Modifier.fillMaxSize(),
        contentPadding = PaddingValues(start = 12.dp, end = 12.dp, top = 6.dp, bottom = bottom + 8.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        item {
            Button(onClick = { picker.launch(arrayOf("*/*")) }, modifier = Modifier.fillMaxWidth().height(52.dp)) {
                Text(if (fa) "افزودن فایل ‎.conf" else "Add .conf file")
            }
            if (failed) Text(if (fa) "این فایل خوانده نشد" else "Could not read this file",
                color = MaterialTheme.colorScheme.error)
        }
        items(list, key = { it.first }) { (id, name) ->
            Row(
                Modifier.fillMaxWidth().glass(RoundedCornerShape(24.dp))
                    .clickable { onAction(MainAction.SelectServer(id)) }
                    .padding(horizontal = 18.dp, vertical = 10.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                RadioButton(selected = id == selectedGuid, onClick = { onAction(MainAction.SelectServer(id)) })
                Text(name, Modifier.weight(1f).padding(horizontal = 8.dp))
                TextButton(onClick = {
                    MmkvManager.removeServer(id)
                    list = loadWireGuard()
                    onAction(MainAction.RefreshGroups)
                }) { Text(if (fa) "حذف" else "Delete") }
            }
        }
    }
}
''')
print('fixes applied')

# 7) usage bar, fastest-server button, title, ping colors, flapping crows
s=rd(P)
s=sub(s,'color = if (row.testDelayMillis < 0L) colorPingRed else colorPing,','''color = if (row.testDelayMillis < 0L) colorPingRed else if (row.testDelayMillis < 500L) colorPing
                        else if (row.testDelayMillis < 1200L) androidx.compose.ui.graphics.Color(0xFFFFC53D) else androidx.compose.ui.graphics.Color(0xFFFF6961),''')
wr(P,s)
T='main/component/MainTopBar.kt'
wr(T,sub(rd(T),'title = stringResource(R.string.title_server),','title = "KarasuNet",'))
wr('main/component/QuickPanel.kt','''package com.v2ray.ang.ui.mobile.main.component

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.unit.dp
import com.v2ray.ang.handler.MmkvManager
import com.v2ray.ang.ui.mobile.compose.glass
import com.v2ray.ang.ui.mobile.main.MainAction
import com.v2ray.ang.vm.MainViewModel
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

@Composable
internal fun QuickPanel(groupId: String, vm: MainViewModel, isRunning: Boolean, onAction: (MainAction) -> Unit) {
    val fa = LocalConfiguration.current.locales[0].language == "fa"
    val state by remember(groupId) { vm.serverGroupState(groupId) }.collectAsState()
    val info = remember(groupId, state.rows.size) { MmkvManager.decodeSubscription(groupId)?.usageInfo }
    val scope = rememberCoroutineScope()
    var busy by remember { mutableStateOf(false) }
    val gb = 1073741824.0
    Row(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 4.dp), verticalAlignment = Alignment.CenterVertically) {
        if (info != null && (info.total > 0 || info.used > 0)) {
            Column(Modifier.width(170.dp).glass(RoundedCornerShape(18.dp)).padding(horizontal = 12.dp, vertical = 8.dp)) {
                Text(if (info.total > 0) "%.1f / %.1f GB".format(info.used / gb, info.total / gb) else "%.1f GB".format(info.used / gb),
                    style = MaterialTheme.typography.labelMedium)
                if (info.total > 0) LinearProgressIndicator(
                    progress = { (info.used.toFloat() / info.total).coerceIn(0f, 1f) },
                    modifier = Modifier.fillMaxWidth().padding(top = 6.dp))
                if (info.expire > 0) {
                    val days = ((info.expire - System.currentTimeMillis() / 1000) / 86400).coerceAtLeast(0)
                    Text(if (fa) "$days روز مانده" else "$days days left", style = MaterialTheme.typography.labelSmall)
                }
            }
        }
        Spacer(Modifier.weight(1f))
        Button(enabled = !busy && state.rows.isNotEmpty(), onClick = {
            scope.launch {
                busy = true
                onAction(MainAction.TestRealAllServers)
                var waited = 0
                do { delay(1000); waited++ }
                while (waited < 30 && vm.serverGroupState(groupId).value.rows.any { it.testDelayMillis == 0L })
                vm.serverGroupState(groupId).value.rows.filter { it.testDelayMillis > 0L }
                    .minByOrNull { it.testDelayMillis }?.let {
                        onAction(MainAction.SelectServer(it.guid))
                        onAction(if (isRunning) MainAction.RestartService else MainAction.ToggleService)
                    }
                busy = false
            }
        }) { Text(if (busy) "…" else if (fa) "⚡ سریع‌ترین" else "⚡ Fastest") }
    }
}
''')
s=rd(M)
s=sub(s,'} else {\n                        if (groups.size > 1) {','''} else {
                        groups.getOrNull(pagerState.currentPage)?.let { QuickPanel(it.id, mainViewModel, isRunning, onAction) }
                        if (groups.size > 1) {''')
wr(M,s)
s=rd('compose/Theme.kt')
s=sub(s,'private fun Modifier.crowBackground(): Modifier = drawWithCache {','''@Composable
private fun Modifier.crowBackground(): Modifier {
    val time = rememberInfiniteTransition(label = "crows").animateFloat(
        0f, 6.2832f, infiniteRepeatable(tween(5000, easing = LinearEasing)), label = "t")
    return drawWithCache {''')
s=sub(s,'val crow = PathParser().parsePathString(FLY).toPath()','''val crow = PathParser().parsePathString("M6 70L28 62C34 50 52 48 62 60C76 64 100 64 124 72L170 68L196 74L180 80L198 88L172 88L184 98L140 90C116 100 88 100 66 90C52 82 44 76 30 76Z").toPath()
    val wing = PathParser().parsePathString("M70 70C74 40 96 16 140 2L130 18L150 12L134 30L154 28L132 44L148 46C136 56 122 66 108 74C94 78 80 76 70 70Z").toPath()''')
s=sub(s,'spots.forEach { p ->','''spots.forEachIndexed { n, p ->
            val flap = kotlin.math.sin(time.value * 4f + n * 1.7f) * 0.7f + 0.3f
            val bob = kotlin.math.sin(time.value + n) * 8f''')
s=sub(s,'translate(p[0] * u, p[1] * u)','translate(p[0] * u, (p[1] + bob) * u)')
s=sub(s,'}) { drawPath(crow, Color.Black) }\n        }\n    }\n}','''}) {
                drawPath(crow, Color.Black)
                withTransform({ scale(1f, flap, pivot = Offset(90f, 70f)) }) { drawPath(wing, Color.Black) }
            }
        }
    }
    }
}''')
s=imports(s,' '.join('androidx.compose.animation.core.'+x for x in 'LinearEasing animateFloat infiniteRepeatable rememberInfiniteTransition tween'.split()))
wr('compose/Theme.kt',s)
print('features added')

# 8) update all subscriptions once when the app opens
V=sys.argv[1]+'/V2rayNG/app/src/main/java/com/v2ray/ang/vm/MainViewModel.kt'
s=open(V,encoding='utf-8').read()
s=sub(s,'    // ---------- Action handler ----------','''    private var updatedOnOpen = false
    fun updateAllOnOpen() {
        if (updatedOnOpen) return
        updatedOnOpen = true
        updateSubscriptionsOnly(null)
    }

    // ---------- Action handler ----------''')
open(V,'w',encoding='utf-8').write(s)
s=rd(M)
s=sub(s,'    val latestGroups by rememberUpdatedState(groups)','''    LaunchedEffect(Unit) {
        kotlinx.coroutines.delay(1500)
        mainViewModel.updateAllOnOpen()
    }
    val latestGroups by rememberUpdatedState(groups)''')
wr(M,s)
print('auto update added')

# 9) official WireGuard engine for the WireGuard tab
G=sys.argv[1]+'/V2rayNG/app/build.gradle.kts'
open(G,'a',encoding='utf-8').write('\ndependencies {\n    implementation("com.wireguard.android:tunnel:1.0.20260102")\n}\n')
s=rd(M)
s=sub(s,'WireGuardPage(selectedGuid, bottomBarHeight, onAction)','WireGuardPage(bottomBarHeight, isRunning, onAction)')
wr(M,s)
wr('main/component/WireGuardPage.kt','''package com.v2ray.ang.ui.mobile.main.component

import android.app.Activity
import android.content.Context
import android.net.VpnService
import android.provider.OpenableColumns
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import com.v2ray.ang.ui.mobile.compose.glass
import com.v2ray.ang.ui.mobile.main.MainAction
import com.wireguard.android.backend.GoBackend
import com.wireguard.android.backend.Tunnel
import com.wireguard.config.Config
import java.io.File
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

private class WgTunnel(private val id: String) : Tunnel {
    override fun getName() = id
    override fun onStateChange(newState: Tunnel.State) {}
}

private object Wg {
    private var backend: GoBackend? = null
    private var active: WgTunnel? = null
    fun backend(c: Context) = backend ?: GoBackend(c.applicationContext).also { backend = it }
    fun activeName(c: Context): String? =
        active?.takeIf { backend(c).getState(it) == Tunnel.State.UP }?.getName()
    fun set(c: Context, file: File, up: Boolean) {
        active?.let { backend(c).setState(it, Tunnel.State.DOWN, null) }
        active = null
        if (up) {
            val config = file.inputStream().use { Config.parse(it) }
            val tunnel = WgTunnel("karasu")
            val named = WgTunnel(file.nameWithoutExtension)
            backend(c).setState(named, Tunnel.State.UP, config)
            active = named
        }
    }
}

private fun dir(c: Context) = File(c.filesDir, "wg").apply { mkdirs() }
private fun files(c: Context) = dir(c).listFiles()?.sortedBy { it.name }.orEmpty()

// WireGuard only accepts short ASCII tunnel names.
private fun safeName(raw: String) = raw.removeSuffix(".conf")
    .replace(Regex("[^a-zA-Z0-9_=+.-]"), "").take(15).ifEmpty { "wg" + System.currentTimeMillis() % 100000 }

@Composable
internal fun WireGuardPage(bottom: Dp, v2rayRunning: Boolean, onAction: (MainAction) -> Unit) {
    val context = LocalContext.current
    val fa = LocalConfiguration.current.locales[0].language == "fa"
    val scope = rememberCoroutineScope()
    var list by remember { mutableStateOf(files(context)) }
    var active by remember { mutableStateOf(Wg.activeName(context)) }
    var error by remember { mutableStateOf<String?>(null) }
    var pending by remember { mutableStateOf<File?>(null) }

    fun toggle(file: File, up: Boolean) {
        scope.launch {
            error = null
            try {
                if (up && v2rayRunning) onAction(MainAction.ToggleService)
                withContext(Dispatchers.IO) { Wg.set(context, file, up) }
            } catch (e: Exception) {
                error = e.message ?: e.javaClass.simpleName
            }
            active = Wg.activeName(context)
        }
    }

    val permission = rememberLauncherForActivityResult(ActivityResultContracts.StartActivityForResult()) {
        if (it.resultCode == Activity.RESULT_OK) pending?.let { f -> toggle(f, true) }
    }
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) {
            error = null
            try {
                val bytes = context.contentResolver.openInputStream(uri)!!.use { it.readBytes() }
                Config.parse(bytes.inputStream())
                val shown = context.contentResolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)
                    ?.use { if (it.moveToFirst()) it.getString(0) else null }
                File(dir(context), safeName(shown ?: "wg") + ".conf").writeBytes(bytes)
            } catch (e: Exception) {
                error = if (fa) "این فایل خوانده نشد" else "Could not read this file"
            }
            list = files(context)
        }
    }

    LazyColumn(
        modifier = Modifier.fillMaxSize(),
        contentPadding = PaddingValues(start = 12.dp, end = 12.dp, top = 6.dp, bottom = bottom + 8.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        item {
            Button(onClick = { picker.launch(arrayOf("*/*")) }, modifier = Modifier.fillMaxWidth().height(52.dp)) {
                Text(if (fa) "افزودن فایل ‎.conf" else "Add .conf file")
            }
            error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
        }
        items(list, key = { it.name }) { file ->
            val name = file.nameWithoutExtension
            Row(
                Modifier.fillMaxWidth().glass(RoundedCornerShape(24.dp)).padding(horizontal = 18.dp, vertical = 10.dp),
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(name, Modifier.weight(1f))
                TextButton(onClick = {
                    if (active == name) toggle(file, false)
                    file.delete()
                    list = files(context)
                }) { Text(if (fa) "حذف" else "Delete") }
                Switch(checked = active == name, onCheckedChange = { up ->
                    val ask = if (up) VpnService.prepare(context) else null
                    if (ask != null) {
                        pending = file
                        permission.launch(ask)
                    } else toggle(file, up)
                })
            }
        }
    }
}
''')
s=rd('main/component/WireGuardPage.kt').replace('            val tunnel = WgTunnel("karasu")\n','')
wr('main/component/WireGuardPage.kt',s)
print('official WireGuard engine added')

# 10) tolerate extra lines in .conf files and show why a file fails
W='main/component/WireGuardPage.kt'
s=rd(W)
s=sub(s,'private fun dir(c: Context)','''private val KNOWN = setOf("privatekey", "address", "dns", "listenport", "mtu", "includedapplications",
    "excludedapplications", "publickey", "presharedkey", "allowedips", "endpoint", "persistentkeepalive")

// The official parser rejects any key it does not know, so drop those lines and a leading BOM.
private fun clean(bytes: ByteArray): ByteArray = String(bytes, Charsets.UTF_8).removePrefix("\\uFEFF").lines()
    .map { it.substringBefore('#').trim() }
    .filter { it.startsWith("[") || it.substringBefore('=').trim().lowercase() in KNOWN }
    .joinToString("\\n").toByteArray()

private fun dir(c: Context)''')
s=sub(s,'val bytes = context.contentResolver.openInputStream(uri)!!.use { it.readBytes() }','''val raw = context.contentResolver.openInputStream(uri)!!.use { it.readBytes() }
                if (Regex("(?im)^\\\\s*(jc|jmin|jmax|s1|s2|h1|h2|h3|h4)\\\\s*=").containsMatchIn(String(raw)))
                    throw IllegalArgumentException("AmneziaWG")
                val bytes = clean(raw)''')
s=sub(s,'error = if (fa) "این فایل خوانده نشد" else "Could not read this file"','error = (if (fa) "این فایل خوانده نشد: " else "Could not read this file: ") + (e.message ?: e.toString())')
wr(W,s)
print('conf cleanup added')

# 11) round logo, solid controls, picture on connect card, crows on server cards, WireGuard ping
T='main/component/MainTopBar.kt'
s=rd(T)
s=sub(s,'Icon(painterResource(R.drawable.ic_menu_24dp), contentDescription = stringResource(R.string.acc_open_menu))','''androidx.compose.foundation.Image(
                        painterResource(R.drawable.karasu_icon),
                        contentDescription = stringResource(R.string.acc_open_menu),
                        modifier = Modifier.size(38.dp).clip(androidx.compose.foundation.shape.CircleShape),
                        contentScale = androidx.compose.ui.layout.ContentScale.Crop
                    )''')
wr(T,imports(s,'androidx.compose.foundation.layout.size androidx.compose.ui.draw.clip'))

s=rd(B_F)
s=sub(s,'.glass(RoundedCornerShape(30.dp))','''.clip(RoundedCornerShape(30.dp))
                .paint(painterResource(R.drawable.karasu_icon), sizeToIntrinsics = false,
                    contentScale = androidx.compose.ui.layout.ContentScale.Crop,
                    colorFilter = androidx.compose.ui.graphics.ColorFilter.tint(Color(0x8C000000),
                        androidx.compose.ui.graphics.BlendMode.SrcAtop))''')
s=sub(s,'.glass(CircleShape)','.clip(CircleShape)\n                .background(Color(0xFF17151B))')
wr(B_F,imports(s,'androidx.compose.ui.draw.paint'))

s=rd('compose/Theme.kt')
s+='''
// One flapping crow per card. The animation value is read only while drawing, so scrolling stays light.
@Composable
fun Modifier.crowCard(): Modifier {
    val time = rememberInfiniteTransition(label = "card").animateFloat(
        0f, 6.2832f, infiniteRepeatable(tween(1400, easing = LinearEasing)), label = "w")
    return drawWithCache {
        val body = PathParser().parsePathString("M6 70L28 62C34 50 52 48 62 60C76 64 100 64 124 72L170 68L196 74L180 80L198 88L172 88L184 98L140 90C116 100 88 100 66 90C52 82 44 76 30 76Z").toPath()
        val wing = PathParser().parsePathString("M70 70C74 40 96 16 140 2L130 18L150 12L134 30L154 28L132 44L148 46C136 56 122 66 108 74C94 78 80 76 70 70Z").toPath()
        val k = size.height / 190f
        onDrawBehind {
            val flap = kotlin.math.sin(time.value) * 0.7f + 0.3f
            withTransform({
                translate(size.width * 0.58f, size.height * 0.2f)
                scale(k, k, pivot = Offset.Zero)
            }) {
                drawPath(body, Color(0x99000000))
                withTransform({ scale(1f, flap, pivot = Offset(90f, 70f)) }) { drawPath(wing, Color(0x99000000)) }
            }
        }
    }
}
'''
wr('compose/Theme.kt',s)

s=rd(P)
i=s.index('private fun ServerListItem(')
s=s[:i]+sub(s[i:],'.glass(RoundedCornerShape(24.dp))','.glass(RoundedCornerShape(24.dp))\n            .crowCard()')
wr(P,imports(s,'com.v2ray.ang.ui.mobile.compose.crowCard'))

s=rd(W)
s=sub(s,'Modifier.fillMaxWidth().glass(RoundedCornerShape(24.dp))','Modifier.fillMaxWidth().glass(RoundedCornerShape(24.dp)).crowCard()')
s=sub(s,'private fun dir(c: Context)','''// Ping of the server host from the Endpoint line. It does not test the tunnel itself.
private fun ping(file: File): String = try {
    val host = file.readLines().first { it.startsWith("Endpoint", ignoreCase = true) }
        .substringAfter('=').trim().substringBeforeLast(':').removePrefix("[").removeSuffix("]")
    val process = ProcessBuilder("/system/bin/ping", "-c", "1", "-W", "2", host).redirectErrorStream(true).start()
    val output = process.inputStream.bufferedReader().readText()
    Regex("time=([0-9.]+)").find(output)?.let { "${it.groupValues[1].toFloat().toInt()} ms" } ?: "—"
} catch (e: Exception) {
    "—"
}

private fun dir(c: Context)''')
s=sub(s,'    val scope = rememberCoroutineScope()\n','    val scope = rememberCoroutineScope()\n    val pings = remember { mutableStateMapOf<String, String>() }\n')
s=sub(s,'                Text(name, Modifier.weight(1f))','''                Column(Modifier.weight(1f)) {
                    Text(name, maxLines = 1)
                    TextButton(contentPadding = PaddingValues(0.dp), onClick = {
                        pings[name] = "…"
                        scope.launch { pings[name] = withContext(Dispatchers.IO) { ping(file) } }
                    }) { Text(pings[name] ?: if (fa) "پینگ" else "Ping") }
                }''')
wr(W,imports(s,'com.v2ray.ang.ui.mobile.compose.crowCard'))
print('round 11 applied')

# 12) remove the side menu completely; the logo is only a picture
s=rd(T)
a=s.index('                IconButton(onClick = onMenuClick) {')
z=s.index('contentScale = androidx.compose.ui.layout.ContentScale.Crop',a)
z=s.index('\n                }\n',z)+len('\n                }\n')
s=s[:a]+'''                androidx.compose.foundation.Image(
                    painterResource(R.drawable.karasu_icon),
                    contentDescription = null,
                    modifier = Modifier.padding(horizontal = 8.dp).size(38.dp).clip(androidx.compose.foundation.shape.CircleShape),
                    contentScale = androidx.compose.ui.layout.ContentScale.Crop
                )
'''+s[z:]
wr(T,imports(s,'androidx.compose.foundation.layout.padding'))
s=rd(M)
s=sub(s,'ModalNavigationDrawer(\n        drawerState = drawerState,','ModalNavigationDrawer(\n        drawerState = drawerState,\n        gesturesEnabled = false,')
wr(M,s)
print('side menu removed')

# 13) connect card: solid background with a flapping crow (the picture stretched the card to full screen)
s=rd(B_F)
a=s.index('.paint(painterResource(R.drawable.karasu_icon)')
end='androidx.compose.ui.graphics.BlendMode.SrcAtop))'
z=s.index(end,a)+len(end)
s=s[:a]+'.background(Color(0xFF1C1117))\n                .crowCard()'+s[z:]
wr(B_F,imports(s,'com.v2ray.ang.ui.mobile.compose.crowCard'))
print('connect card fixed')

# 14) several random crows per card, flying back and forth at an angle
s=rd('compose/Theme.kt')
a=s.index('// One flapping crow per card.')
s=s[:a]+'''// Random crows per card. Time is read only while drawing, so scrolling stays light.
@Composable
fun Modifier.crowCard(): Modifier {
    val time = rememberInfiniteTransition(label = "card").animateFloat(
        0f, 6.2832f, infiniteRepeatable(tween(7000, easing = LinearEasing)), label = "w")
    // each crow: height, start phase, tilt in degrees, size, round trips per cycle
    val crows = remember {
        val r = kotlin.random.Random.Default
        List(r.nextInt(2, 5)) {
            floatArrayOf(0.15f + r.nextFloat() * 0.7f, r.nextFloat() * 6.28f, r.nextFloat() * 40f - 20f,
                0.5f + r.nextFloat() * 0.6f, r.nextInt(1, 3).toFloat())
        }
    }
    return drawWithCache {
        val body = PathParser().parsePathString("M6 70L28 62C34 50 52 48 62 60C76 64 100 64 124 72L170 68L196 74L180 80L198 88L172 88L184 98L140 90C116 100 88 100 66 90C52 82 44 76 30 76Z").toPath()
        val wing = PathParser().parsePathString("M70 70C74 40 96 16 140 2L130 18L150 12L134 30L154 28L132 44L148 46C136 56 122 66 108 74C94 78 80 76 70 70Z").toPath()
        val base = size.height / 260f
        onDrawBehind {
            crows.forEach { c ->
                val t = time.value * c[4] + c[1]
                val x = size.width * (0.5f + 0.42f * kotlin.math.sin(t))
                val right = kotlin.math.cos(t) > 0f
                val tilt = if (right) c[2] else -c[2]
                val y = size.height * c[0] + kotlin.math.sin(t) * size.height * 0.2f * (c[2] / 20f)
                val k = base * c[3]
                val flap = kotlin.math.sin(time.value * 9f + c[1]) * 0.7f + 0.3f
                withTransform({
                    translate(x, y)
                    rotate(tilt, pivot = Offset.Zero)
                    scale(if (right) -k else k, k, pivot = Offset.Zero)
                    translate(-100f, -70f)
                }) {
                    drawPath(body, Color(0x99000000))
                    withTransform({ scale(1f, flap, pivot = Offset(90f, 70f)) }) { drawPath(wing, Color(0x99000000)) }
                }
            }
        }
    }
}
'''
s=imports(s,'androidx.compose.runtime.remember')
wr('compose/Theme.kt',s)
print('random crows added')

# 15) fewer and slower crows
s=rd('compose/Theme.kt')
s=sub(s,'tween(5000, easing = LinearEasing)), label = "t")','tween(10000, easing = LinearEasing)), label = "t")')
s=sub(s,'sin(time.value * 4f + n * 1.7f)','sin(time.value * 3f + n * 1.7f)')
a=s.index('val spots = listOf(');z=s.index('onDrawBehind',a)
s=s[:a]+'val spots = listOf(floatArrayOf(20f, 150f, .5f), floatArrayOf(300f, 360f, .5f), floatArrayOf(120f, 640f, .8f))\n    '+s[z:]
s=sub(s,'tween(7000, easing = LinearEasing)), label = "w")','tween(14000, easing = LinearEasing)), label = "w")')
s=sub(s,'List(r.nextInt(2, 5))','List(1)')
s=sub(s,'r.nextInt(1, 3).toFloat()','1f')
s=sub(s,'* 9f + c[1]','* 5f + c[1]')
wr('compose/Theme.kt',s)
print('calmer crows')

# 16) WireGuard subscription link with remaining traffic and time
s=rd(W)
s=sub(s,'private fun dir(c: Context)',r'''private class SubResult(val count: Int, val info: String)

// wireguard://PRIVATEKEY@host:port?publickey=..&address=..#name  ->  .conf text
private fun linkToConf(link: String): Pair<String, String> {
    val u = android.net.Uri.parse(link)
    fun q(k: String) = u.getQueryParameter(k)?.replace(' ', '+')
    val conf = buildString {
        appendLine("[Interface]")
        appendLine("PrivateKey = " + u.userInfo)
        appendLine("Address = " + (q("address") ?: "10.0.0.2/32"))
        appendLine("DNS = " + (q("dns") ?: "1.1.1.1"))
        q("mtu")?.let { appendLine("MTU = $it") }
        appendLine("[Peer]")
        appendLine("PublicKey = " + q("publickey"))
        q("presharedkey")?.let { appendLine("PresharedKey = $it") }
        appendLine("AllowedIPs = 0.0.0.0/0, ::/0")
        appendLine("Endpoint = " + u.encodedAuthority!!.substringAfterLast('@'))
        appendLine("PersistentKeepalive = 25")
    }
    return (u.fragment ?: "") to conf
}

// Accepts a plain .conf, several .conf blocks, wireguard:// links, or any of these in base64.
private fun parseSub(body: String): List<Pair<String, String>> {
    var text = body.trim().removePrefix("\uFEFF")
    if (!text.contains("[Interface]") && !text.contains("://")) {
        text = String(android.util.Base64.decode(text, android.util.Base64.DEFAULT))
    }
    if (text.contains("[Interface]")) {
        return text.split("[Interface]").drop(1).map { "" to "[Interface]$it" }
    }
    return text.lines().map { it.trim() }.filter { it.startsWith("wireguard://") }.map { linkToConf(it) }
}

private fun usageText(header: String?, fa: Boolean): String {
    if (header == null) return if (fa) "سرور حجم و زمان را اعلام نکرده" else "No usage info from server"
    val v = header.split(';').mapNotNull {
        val p = it.split('=')
        if (p.size == 2) p[1].trim().toDoubleOrNull()?.let { n -> p[0].trim().lowercase() to n } else null
    }.toMap()
    val gb = 1073741824.0
    val total = v["total"] ?: 0.0
    val left = (total - (v["upload"] ?: 0.0) - (v["download"] ?: 0.0)).coerceAtLeast(0.0)
    val traffic = if (total > 0) "%.1f / %.1f GB".format(left / gb, total / gb) else if (fa) "نامحدود" else "Unlimited"
    val expire = v["expire"] ?: 0.0
    val seconds = expire - System.currentTimeMillis() / 1000.0
    val time = if (expire <= 0) (if (fa) "نامحدود" else "Unlimited")
        else if (seconds <= 0) (if (fa) "تمام شده" else "Expired")
        else "${kotlin.math.ceil(seconds / 86400).toInt()} " + (if (fa) "روز" else "days")
    return (if (fa) "حجم باقی‌مانده: " else "Traffic left: ") + traffic + "\n" +
        (if (fa) "زمان باقی‌مانده: " else "Time left: ") + time
}

private fun updateSub(c: Context, url: String, fa: Boolean): SubResult {
    val con = java.net.URL(url).openConnection() as java.net.HttpURLConnection
    con.connectTimeout = 15000
    con.readTimeout = 15000
    con.setRequestProperty("User-Agent", "v2rayNG KarasuNet")
    try {
        check(con.responseCode == 200) { "HTTP ${con.responseCode}" }
        val header = con.getHeaderField("subscription-userinfo")
        val body = con.inputStream.bufferedReader().readText()
        val items = parseSub(body).mapIndexed { i, (name, conf) ->
            val bytes = clean(conf.toByteArray())
            Config.parse(bytes.inputStream())
            safeName("sub${i + 1}_$name") to bytes
        }
        check(items.isNotEmpty()) { if (fa) "کانفیگ وایرگارد در این لینک نبود" else "No WireGuard config in this link" }
        // Old files are removed only after the new ones have been read successfully.
        dir(c).listFiles()?.filter { it.name.matches(Regex("sub[0-9]+_.*")) }?.forEach { it.delete() }
        items.forEach { (name, bytes) -> File(dir(c), "$name.conf").writeBytes(bytes) }
        return SubResult(items.size, usageText(header, fa))
    } finally {
        con.disconnect()
    }
}

@Composable
private fun SubscriptionBox(fa: Boolean, onUpdated: () -> Unit) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val prefs = remember { context.getSharedPreferences("wg_sub", Context.MODE_PRIVATE) }
    var url by remember { mutableStateOf(prefs.getString("url", "").orEmpty()) }
    var info by remember { mutableStateOf(prefs.getString("info", "").orEmpty()) }
    var error by remember { mutableStateOf("") }
    var busy by remember { mutableStateOf(false) }

    Column(Modifier.fillMaxWidth().padding(top = 8.dp).glass(RoundedCornerShape(24.dp)).padding(14.dp)) {
        OutlinedTextField(value = url, onValueChange = { url = it }, singleLine = true,
            modifier = Modifier.fillMaxWidth(), label = { Text(if (fa) "لینک ساب" else "Subscription link") })
        Button(enabled = !busy && url.isNotBlank(), modifier = Modifier.fillMaxWidth().padding(top = 8.dp), onClick = {
            busy = true
            error = ""
            scope.launch {
                try {
                    val link = url.trim()
                    val result = withContext(Dispatchers.IO) { updateSub(context, link, fa) }
                    info = result.info
                    prefs.edit().putString("url", link).putString("info", info).apply()
                    onUpdated()
                } catch (e: Exception) {
                    error = e.message ?: e.javaClass.simpleName
                }
                busy = false
            }
        }) { Text(if (busy) "…" else if (fa) "دریافت و به‌روزرسانی" else "Update") }
        if (info.isNotEmpty()) Text(info, Modifier.padding(top = 8.dp))
        if (error.isNotEmpty()) Text(error, color = MaterialTheme.colorScheme.error)
    }
}

private fun dir(c: Context)''')
s=sub(s,'error?.let { Text(it, color = MaterialTheme.colorScheme.error) }','error?.let { Text(it, color = MaterialTheme.colorScheme.error) }\n            SubscriptionBox(fa) { list = files(context) }')
wr(W,s)
print('WireGuard subscription added')

# 17) minimal buttons: outline or text only, smaller switch and tab bars
s=rd(W)
s=sub(s,'Button(onClick = { picker.launch(arrayOf("*/*")) }, modifier = Modifier.fillMaxWidth().height(52.dp)) {','OutlinedButton(onClick = { picker.launch(arrayOf("*/*")) }, modifier = Modifier.fillMaxWidth().height(40.dp)) {')
s=sub(s,'Button(enabled = !busy && url.isNotBlank(), modifier = Modifier.fillMaxWidth().padding(top = 8.dp),','TextButton(enabled = !busy && url.isNotBlank(), modifier = Modifier.align(Alignment.End),')
wr(W,s)
Q='main/component/QuickPanel.kt'
wr(Q,sub(rd(Q),'Button(enabled = !busy && state.rows.isNotEmpty(),','TextButton(enabled = !busy && state.rows.isNotEmpty(),'))
s=rd(B_F)
s=sub(s,'Modifier.scale(1.3f).semantics','Modifier.semantics')
s=sub(s,'.padding(horizontal = 20.dp, vertical = 16.dp),','.padding(horizontal = 20.dp, vertical = 12.dp),')
s=sub(s,'.padding(6.dp)','.padding(4.dp)')
s=sub(s,'.padding(vertical = 8.dp),','.padding(vertical = 4.dp),')
wr(B_F,s)
wr(P,sub(rd(P),'.padding(vertical = 8.dp),\n                contentAlignment','.padding(vertical = 5.dp),\n                contentAlignment'))
print('minimal buttons')

# 18) one continuous background: see-through top bar and list rows, no divider lines
C='compose/Components.kt'
s=rd(C)
clear='androidx.compose.ui.graphics.Color.Transparent'
s=sub(s,'containerColor = MaterialTheme.colorScheme.surface,\n                titleContentColor',f'containerColor = {clear},\n                scrolledContainerColor = {clear},\n                titleContentColor')
for name in ('fun ReorderableListItem(','fun ReorderableGridItem('):
    i=s.index(name)
    s=s[:i]+sub(s[i:],'Surface(\n',f'Surface(\n        color = {clear},\n        contentColor = MaterialTheme.colorScheme.onSurface,\n')
wr(C,s)
s=rd(P)
assert 'ItemDivider()\n' in s
wr(P,s.replace('ItemDivider()\n','\n'))
print('one background')

# 19) saved WireGuard subscriptions (several), auto update, full names, report skipped configs
s=rd(W)
a=s.index('private class SubResult');u0=s.index('private fun usageText(');u1=s.index('private fun updateSub(');z=s.index('private fun dir(c: Context)')
parse=r'''private var subVersion by mutableIntStateOf(0)
private var autoUpdated = false

private fun subPrefs(c: Context) = c.getSharedPreferences("wg_sub", Context.MODE_PRIVATE)

private fun label(c: Context, file: String): String {
    subVersion // redraw names after an update
    return subPrefs(c).getString("name:$file", null) ?: file
}

// wireguard://KEY@host:port?publickey=..&address=..#name  ->  name and .conf text
private fun linkToConf(link: String): Pair<String, String> {
    val body = link.substringAfter("://")
    val name = android.net.Uri.decode(body.substringAfter('#', ""))
    val main = body.substringBefore('#')
    val head = main.substringBefore('?')
    val q = main.substringAfter('?', "").split('&').associate {
        it.substringBefore('=').lowercase() to android.net.Uri.decode(it.substringAfter('=', ""))
    }
    val conf = buildString {
        appendLine("[Interface]")
        appendLine("PrivateKey = " + android.net.Uri.decode(head.substringBeforeLast('@')))
        appendLine("Address = " + (q["address"] ?: "10.0.0.2/32"))
        appendLine("DNS = " + (q["dns"] ?: "1.1.1.1"))
        q["mtu"]?.let { appendLine("MTU = $it") }
        appendLine("[Peer]")
        appendLine("PublicKey = " + (q["publickey"] ?: q["public_key"] ?: ""))
        q["presharedkey"]?.let { appendLine("PresharedKey = $it") }
        appendLine("AllowedIPs = 0.0.0.0/0, ::/0")
        appendLine("Endpoint = " + head.substringAfterLast('@').trimEnd('/'))
        appendLine("PersistentKeepalive = 25")
    }
    return name to conf
}

// Returns (name, conf or link). Every non-empty link line is kept, so nothing disappears silently.
private fun parseSub(body: String): List<Pair<String, String>> {
    var text = body.trim().removePrefix("\uFEFF")
    if (!text.contains("[Interface]") && !text.contains("://")) {
        text = String(android.util.Base64.decode(text, android.util.Base64.DEFAULT))
    }
    if (text.contains("[Interface]")) {
        return text.split("[Interface]").drop(1).map { "" to "[Interface]$it" }
    }
    return text.lines().map { it.trim() }.filter { it.contains("://") }.map {
        android.net.Uri.decode(it.substringAfter('#', "")) to it
    }
}

'''
rest=r'''private fun loadSubs(c: Context): List<org.json.JSONObject> {
    val p = subPrefs(c)
    val saved = p.getString("subs", null)
    if (saved != null) {
        val arr = org.json.JSONArray(saved)
        return List(arr.length()) { arr.getJSONObject(it) }
    }
    val old = p.getString("url", "").orEmpty()
    return if (old.isEmpty()) emptyList() else listOf(newSub(1, old))
}

private fun newSub(id: Int, url: String) = org.json.JSONObject().put("id", id).put("url", url)
    .put("name", android.net.Uri.parse(url).host ?: "Sub $id").put("info", "")

private fun saveSubs(c: Context, subs: List<org.json.JSONObject>) {
    subPrefs(c).edit().putString("subs", org.json.JSONArray(subs).toString()).apply()
}

private fun removeFiles(c: Context, id: Int) {
    dir(c).listFiles()?.filter { it.name.startsWith("s${id}_") }?.forEach { it.delete() }
}

private fun updateSub(c: Context, sub: org.json.JSONObject, fa: Boolean): String {
    val con = java.net.URL(sub.getString("url")).openConnection() as java.net.HttpURLConnection
    con.connectTimeout = 15000
    con.readTimeout = 15000
    con.setRequestProperty("User-Agent", "v2rayNG KarasuNet")
    try {
        check(con.responseCode == 200) { "HTTP ${con.responseCode}" }
        val header = con.getHeaderField("subscription-userinfo")
        val skipped = mutableListOf<String>()
        val items = parseSub(con.inputStream.bufferedReader().readText()).mapIndexedNotNull { i, (name, raw) ->
            val title = name.ifEmpty { "Config ${i + 1}" }
            try {
                val scheme = raw.substringBefore("://").lowercase()
                val conf = if (raw.startsWith("[")) raw else {
                    require(scheme == "wireguard" || scheme == "wg") { "$scheme://" }
                    linkToConf(raw).second
                }
                val bytes = clean(conf.toByteArray())
                Config.parse(bytes.inputStream())
                title to bytes
            } catch (e: Exception) {
                skipped.add("$title (${e.message ?: e.javaClass.simpleName})")
                null
            }
        }
        check(items.isNotEmpty()) { skipped.firstOrNull() ?: if (fa) "کانفیگی در این لینک نبود" else "No config in this link" }
        val id = sub.getInt("id")
        removeFiles(c, id)
        dir(c).listFiles()?.filter { it.name.matches(Regex("sub[0-9]+_.*")) }?.forEach { it.delete() }
        val edit = subPrefs(c).edit()
        items.forEachIndexed { i, (title, bytes) ->
            val file = "s${id}_" + "${i + 1}".padStart(3, '0')
            File(dir(c), "$file.conf").writeBytes(bytes)
            edit.putString("name:$file", title)
        }
        edit.apply()
        val count = (if (fa) "تعداد کانفیگ: " else "Configs: ") + items.size
        val lost = if (skipped.isEmpty()) "" else
            "\n" + (if (fa) "خوانده نشد: " else "Skipped: ") + skipped.joinToString("، ")
        return usageText(header, fa) + "\n" + count + lost
    } finally {
        con.disconnect()
    }
}

@Composable
private fun SubscriptionBox(fa: Boolean, onUpdated: () -> Unit) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var subs by remember { mutableStateOf(loadSubs(context)) }
    var url by remember { mutableStateOf("") }
    var error by remember { mutableStateOf("") }
    var busy by remember { mutableStateOf(false) }

    fun refresh(targets: List<org.json.JSONObject>) {
        if (busy) return
        busy = true
        error = ""
        scope.launch {
            for (sub in targets) {
                try {
                    val info = withContext(Dispatchers.IO) { updateSub(context, sub, fa) }
                    sub.put("info", info)
                    subs = subs.filter { it.getInt("id") != sub.getInt("id") } + sub
                    subs = subs.sortedBy { it.getInt("id") }
                    saveSubs(context, subs)
                    subVersion++
                    onUpdated()
                } catch (e: Exception) {
                    error = sub.getString("name") + ": " + (e.message ?: e.javaClass.simpleName)
                }
            }
            busy = false
        }
    }

    LaunchedEffect(Unit) {
        if (!autoUpdated && subs.isNotEmpty()) {
            autoUpdated = true
            refresh(subs)
        }
    }

    Column(Modifier.fillMaxWidth().padding(top = 8.dp).glass(RoundedCornerShape(24.dp)).padding(14.dp)) {
        subs.forEach { sub ->
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(sub.getString("name"), Modifier.weight(1f), maxLines = 1)
                TextButton(enabled = !busy, onClick = { refresh(listOf(sub)) }) { Text(if (fa) "آپدیت" else "Update") }
                TextButton(enabled = !busy, onClick = {
                    removeFiles(context, sub.getInt("id"))
                    subs = subs.filter { it !== sub }
                    saveSubs(context, subs)
                    onUpdated()
                }) { Text(if (fa) "حذف" else "Delete") }
            }
            Text(sub.getString("info"), style = MaterialTheme.typography.bodySmall)
        }
        OutlinedTextField(value = url, onValueChange = { url = it }, singleLine = true,
            modifier = Modifier.fillMaxWidth(), label = { Text(if (fa) "افزودن لینک ساب" else "Add subscription link") })
        TextButton(enabled = !busy && url.isNotBlank(), modifier = Modifier.align(Alignment.End), onClick = {
            val link = url.trim()
            val old = subs.firstOrNull { it.getString("url") == link }
            val sub = old ?: newSub((subs.maxOfOrNull { it.getInt("id") } ?: 0) + 1, link)
            if (old == null) {
                subs = subs + sub
                saveSubs(context, subs)
            }
            url = ""
            refresh(listOf(sub))
        }) { Text(if (busy) "…" else if (fa) "ذخیره و دریافت" else "Save") }
        if (error.isNotEmpty()) Text(error, color = MaterialTheme.colorScheme.error)
    }
}

'''
s=s[:a]+parse+s[u0:u1]+rest+s[z:]
s=sub(s,'Text(name, maxLines = 1)\n','Text(label(context, name), maxLines = 1)\n')
wr(W,s)
print('saved subscriptions added')

# 20) one slim bottom bar instead of the big connect card + tab bar; tighter WireGuard cards
s=rd(B_F)
s=s[:s.index('@Composable\nfun MainBottomBar(')]+r'''@Composable
fun MainBottomBar(
    displayText: String,
    isRunning: Boolean,
    isDarkTheme: Boolean,
    onAction: (MainAction) -> Unit,
    modifier: Modifier = Modifier,
    onNavigate: (MainDestination) -> Unit = {}
) {
    val fa = androidx.compose.ui.platform.LocalConfiguration.current.locales[0].language == "fa"
    val wireGuard = serverType == 1 // WireGuard cards have their own switches
    val label = stringResource(if (isRunning) R.string.acc_stop else R.string.acc_start)

    @Composable
    fun nav(target: MainDestination) {
        androidx.compose.material3.IconButton(onClick = { onNavigate(target) }) {
            Icon(painterResource(target.iconRes), contentDescription = stringResource(target.labelRes),
                tint = Color(0xFFA1A1A8))
        }
    }

    Row(
        modifier = modifier
            .widthIn(max = 480.dp)
            .fillMaxWidth()
            .windowInsetsPadding(WindowInsets.navigationBars)
            .padding(horizontal = 16.dp, vertical = 8.dp)
            .clip(CircleShape)
            .background(Color(0xF217151B))
            .border(1.dp, Color(0x26FFFFFF), CircleShape)
            .padding(horizontal = 6.dp, vertical = 6.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        nav(MainDestination.Subscriptions)
        Column(
            Modifier.weight(1f)
                .clickable(enabled = !wireGuard) { onAction(MainAction.TestCurrentServer) }
                .padding(horizontal = 8.dp)
        ) {
            Text(
                if (wireGuard) "WireGuard"
                else if (isRunning) (if (fa) "متصل" else "Connected")
                else (if (fa) "قطع" else "Disconnected"),
                style = MaterialTheme.typography.titleSmall, maxLines = 1
            )
            if (!wireGuard) Text(displayText, style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 1, overflow = TextOverflow.Ellipsis)
        }
        if (!wireGuard) androidx.compose.foundation.layout.Box(
            modifier = Modifier.size(48.dp).clip(CircleShape)
                .background(if (isRunning) Color(0xFFD7192A) else Color(0xFF3A3A42))
                .clickable { onAction(MainAction.ToggleService) }
                .semantics { contentDescription = label },
            contentAlignment = Alignment.Center
        ) {
            if (isRunning) androidx.compose.foundation.layout.Box(Modifier.size(16.dp).background(Color.White))
            else Icon(painterResource(R.drawable.ic_play_24dp), contentDescription = null, tint = Color.White)
        }
        nav(MainDestination.Settings)
    }
}
'''
wr(B_F,imports(s,'androidx.compose.foundation.border androidx.compose.foundation.layout.size'))
s=rd(W)
s=sub(s,'.crowCard().padding(horizontal = 18.dp, vertical = 10.dp)','.crowCard().padding(horizontal = 16.dp, vertical = 2.dp)')
wr(W,s)
print('slim bottom bar')

# 21) show the IP line again; hide groups that have no subscription link
s=rd(B_F)
s=sub(s,'color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 1, overflow','color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 3, overflow')
s=sub(s,'.clip(CircleShape)\n            .background(Color(0xF217151B))\n            .border(1.dp, Color(0x26FFFFFF), CircleShape)',
    '.clip(RoundedCornerShape(32.dp))\n            .background(Color(0xF217151B))\n            .border(1.dp, Color(0x26FFFFFF), RoundedCornerShape(32.dp))')
wr(B_F,s)
s=rd(M)
found=list(re.finditer(r'(?m)^([ \t]*)val groups\b(?=\s*(?:by|=|:)).*\n',s))
assert len(found)==1,f'groups declaration found {len(found)} times'
m=found[0]
# end of the declaration = next line with the same indentation
nxt=re.compile(rf'(?m)^{m[1]}(?![ \t)\]}}.?\n])').search(s,m.end())
assert nxt,'end of groups declaration not found'
# Without any subscription keep every group, so manual configs stay reachable.
new=(m[1]+'val groups = allGroups.filter { !MmkvManager.decodeSubscription(it.id)?.url.isNullOrBlank() }\n'
     +m[1]+'    .ifEmpty { allGroups }\n')
s=s[:m.start()]+m[0].replace('val groups','val allGroups',1)+s[m.end():nxt.start()]+new+s[nxt.start():]
wr(M,imports(s,'com.v2ray.ang.handler.MmkvManager'))
print('IP line and default group fixed')

# 22) show the update result: copy the object so Compose redraws, add the time, errors on top
s=rd(W)
s=sub(s,'sub.put("info", info)\n','''val time = java.text.SimpleDateFormat("HH:mm:ss", java.util.Locale.US).format(java.util.Date())
                    val updated = org.json.JSONObject(sub.toString())
                        .put("info", info + "\\n" + (if (fa) "آخرین آپدیت: " else "Updated: ") + time)
''')
s=sub(s,'subs = subs.filter { it.getInt("id") != sub.getInt("id") } + sub\n','subs = subs.filter { it.getInt("id") != sub.getInt("id") } + updated\n')
err='        if (error.isNotEmpty()) Text(error, color = MaterialTheme.colorScheme.error)\n'
s=sub(s,err,'')
s=sub(s,'        subs.forEach { sub ->\n',err+'        if (busy) Text(if (fa) "در حال دریافت…" else "Updating…")\n        subs.forEach { sub ->\n')
wr(W,s)
print('update result visible')

# 23) full-width usage card with the fastest button inside
s=rd(Q)
a=s.index('    Row(Modifier.fillMaxWidth().padding(horizontal = 12.dp')
b=s.index('TextButton(enabled = !busy',a)
end='else "⚡ Fastest") }\n'
e=s.index(end,b)+len(end)
button=s[b:e]
s=s[:a]+'''    val fastest: @Composable () -> Unit = {
        '''+button+'''    }
    if (info == null || (info.total <= 0 && info.used <= 0)) {
        Row(Modifier.fillMaxWidth().padding(horizontal = 12.dp), horizontalArrangement = Arrangement.End) { fastest() }
    } else {
        val limited = info.total > 0
        val used = if (limited) (info.used.toFloat() / info.total).coerceIn(0f, 1f) else 0f
        val days = ((info.expire - System.currentTimeMillis() / 1000) / 86400).coerceAtLeast(0)
        val dim = MaterialTheme.colorScheme.onSurfaceVariant
        val big = MaterialTheme.typography.headlineSmall.copy(fontWeight = androidx.compose.ui.text.font.FontWeight.Bold)
        Column(Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 4.dp)
            .glass(RoundedCornerShape(24.dp)).padding(start = 18.dp, end = 12.dp, top = 14.dp, bottom = 4.dp)) {
            Row(Modifier.fillMaxWidth().padding(end = 6.dp)) {
                Column(Modifier.weight(1f)) {
                    Text(if (fa) (if (limited) "حجم باقی‌مانده" else "حجم مصرفی") else (if (limited) "Data left" else "Data used"),
                        style = MaterialTheme.typography.labelMedium, color = dim)
                    Text("%.1f GB".format((if (limited) (info.total - info.used).coerceAtLeast(0) else info.used) / gb), style = big)
                }
                Column(horizontalAlignment = Alignment.End) {
                    Text(if (fa) "زمان" else "Time left", style = MaterialTheme.typography.labelMedium, color = dim)
                    Text(if (info.expire <= 0) "∞" else if (fa) "$days روز" else "$days days", style = big)
                }
            }
            if (limited) Box(Modifier.padding(top = 10.dp, end = 6.dp).fillMaxWidth().height(8.dp)
                .clip(RoundedCornerShape(4.dp)).background(androidx.compose.ui.graphics.Color(0x26FFFFFF))) {
                Box(Modifier.fillMaxWidth(used).fillMaxHeight().background(MaterialTheme.colorScheme.primary))
            }
            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                Text(if (!limited) "" else (if (fa) "مصرف: " else "Used: ") + "%.1f / %.1f GB".format(info.used / gb, info.total / gb),
                    Modifier.weight(1f), style = MaterialTheme.typography.labelMedium, color = dim)
                fastest()
            }
        }
    }
}
'''
wr(Q,imports(s,'androidx.compose.foundation.background androidx.compose.ui.draw.clip'))
print('usage card widened')

# 24) solid red "Add .conf" button; ask the subscription as several clients and keep the fullest answer
s=rd(W)
s,n=re.subn(r'OutlinedButton\((onClick = \{ picker\.launch[^\n]*)\) \{\n',
    lambda m:'androidx.compose.material3.Button('+m[1]+', colors = androidx.compose.material3.ButtonDefaults.buttonColors(containerColor = androidx.compose.ui.graphics.Color(0xFFD7192A), contentColor = androidx.compose.ui.graphics.Color.White)) {\n',s)
assert n==1,'conf button'
a=s.index('    val con = java.net.URL(sub.getString("url"))')
end='val header = con.getHeaderField("subscription-userinfo")\n'
z=s.index(end,a)+len(end)
s=s[:a]+'    val (header, body) = fetchSub(sub.getString("url"))\n    try {\n'+s[z:]
s=sub(s,'parseSub(con.inputStream.bufferedReader().readText())','parseSub(body)')
s=sub(s,'        con.disconnect()\n','')
s=sub(s,'private fun updateSub(',r'''// Some panels send a different list to each client, so try a few and keep the biggest.
private fun fetchSub(url: String): Pair<String?, String> {
    var best: Pair<String?, String>? = null
    var most = -1
    var failure: Exception? = null
    for (agent in listOf("v2rayNG KarasuNet", "WireGuard", "Hiddify")) {
        try {
            val con = java.net.URL(url).openConnection() as java.net.HttpURLConnection
            con.connectTimeout = 15000
            con.readTimeout = 15000
            con.setRequestProperty("User-Agent", agent)
            try {
                check(con.responseCode == 200) { "HTTP ${con.responseCode}" }
                val header = con.getHeaderField("subscription-userinfo")
                val body = con.inputStream.bufferedReader().readText()
                val count = runCatching {
                    parseSub(body).count {
                        it.second.startsWith("[") || it.second.startsWith("wireguard://") || it.second.startsWith("wg://")
                    }
                }.getOrDefault(0)
                if (count > most) {
                    most = count
                    best = header to body
                }
            } finally {
                con.disconnect()
            }
        } catch (e: Exception) {
            failure = e
        }
    }
    return best ?: throw failure!!
}

private fun updateSub(''')
wr(W,s)
print('conf button and fuller subscription')

# 25) solid red "Fastest" button; solid bottom bar with small flying crows
s=rd(Q)
assert s.count('TextButton(enabled = !busy')==1,'fastest button'
wr(Q,s.replace('TextButton(enabled = !busy','androidx.compose.material3.Button(colors = androidx.compose.material3.ButtonDefaults.buttonColors(containerColor = androidx.compose.ui.graphics.Color(0xFFD7192A), contentColor = androidx.compose.ui.graphics.Color.White), enabled = !busy'))
s=sub(rd(B_F),'.background(Color(0xF217151B))','.barCrows()')
s+=r'''
private const val BAR_CROW = "M8 70L30 62C34 52 50 50 60 60C68 64 76 66 84 68C86 44 100 22 130 4L126 18L144 8L134 26L154 20L138 38L156 36L134 52L148 54C136 64 128 70 122 74C134 76 146 78 156 80L192 76L182 86L196 94L178 94L186 106L150 96C134 102 116 106 98 104C76 102 60 92 48 80C42 76 36 76 32 74Z"

// Opaque red bar with nine small crows flying to the left. Only the drawing is repeated, not the layout.
@Composable
private fun Modifier.barCrows(): Modifier {
    val crow = remember { PathParser().parsePathString(BAR_CROW).toPath() }
    val time = rememberInfiniteTransition(label = "crows").animateFloat(
        0f, 1f, infiniteRepeatable(tween(14000, easing = LinearEasing)), label = "time")
    return drawBehind {
        drawRect(Brush.horizontalGradient(listOf(Color(0xFF2A080E), Color(0xFF741420), Color(0xFF2A080E))))
        val t = time.value
        for (i in 0 until 9) {
            val speed = 1 + i % 3
            val way = (i * 0.137f + t * speed) % 1f
            val x = (1f - way) * (size.width + 60.dp.toPx()) - 30.dp.toPx()
            val y = size.height * (0.05f + (i * 0.31f) % 0.7f)
            val k = (13 + i % 4 * 4).dp.toPx() / 200f
            val flap = 0.7f + 0.3f * kotlin.math.sin((t * 28 + i * 0.17f) * 6.2832f)
            withTransform({
                translate(x, y)
                scale(k, k, pivot = Offset.Zero)
                scale(1f, flap, pivot = Offset(100f, 75f))
            }) { drawPath(crow, Color.Black) }
        }
    }
}
'''
wr(B_F,imports(s,' '.join('androidx.compose.'+x for x in 'animation.core.LinearEasing animation.core.animateFloat animation.core.infiniteRepeatable animation.core.rememberInfiniteTransition animation.core.tween runtime.Composable runtime.remember ui.draw.drawBehind ui.geometry.Offset ui.graphics.Brush ui.graphics.drawscope.withTransform ui.graphics.vector.PathParser'.split())))
print('fastest button and crow bar')

# 27) server cards look like the bottom bar
s=rd('compose/Theme.kt')
s=s[:s.index('// Random crows per card.')]+r'''private const val CARD_CROW = "M8 70L30 62C34 52 50 50 60 60C68 64 76 66 84 68C86 44 100 22 130 4L126 18L144 8L134 26L154 20L138 38L156 36L134 52L148 54C136 64 128 70 122 74C134 76 146 78 156 80L192 76L182 86L196 94L178 94L186 106L150 96C134 102 116 106 98 104C76 102 60 92 48 80C42 76 36 76 32 74Z"

// Dark red card with small flying crows. Time is read only while drawing, so scrolling stays light.
@Composable
fun Modifier.crowCard(): Modifier {
    val crow = remember { PathParser().parsePathString(CARD_CROW).toPath() }
    // Each card draws its own flock: x start, height, size, speed, flap phase, tilt, direction.
    val flock = remember {
        val r = kotlin.random.Random.Default
        val left = r.nextBoolean()
        List(r.nextInt(3, 9)) {
            floatArrayOf(r.nextFloat(), 0.03f + r.nextFloat() * 0.75f, 11f + r.nextFloat() * 17f,
                r.nextInt(1, 4).toFloat(), r.nextFloat() * 6.28f, r.nextFloat() * 30f - 15f,
                if (r.nextInt(4) == 0) (if (left) 1f else -1f) else (if (left) -1f else 1f))
        }
    }
    val time = rememberInfiniteTransition(label = "card").animateFloat(
        0f, 1f, infiniteRepeatable(tween(22000, easing = LinearEasing)), label = "w")
    return drawBehind {
        drawRect(Brush.horizontalGradient(listOf(Color(0xFF1E060A), Color(0xFF551019), Color(0xFF1E060A))))
        val t = time.value
        flock.forEach { c ->
            val way = (c[0] + t * c[3]) % 1f
            val right = c[6] > 0f
            val x = (if (right) way else 1f - way) * (size.width + 60.dp.toPx()) - 30.dp.toPx()
            val y = size.height * c[1]
            val k = c[2].dp.toPx() / 200f
            val flap = 0.7f + 0.3f * kotlin.math.sin(t * 40f * 6.2832f + c[4])
            withTransform({
                translate(x, y)
                rotate(if (right) -c[5] else c[5], pivot = Offset.Zero)
                scale(if (right) -k else k, k, pivot = Offset.Zero)
                translate(-100f, -75f)
                scale(1f, flap, pivot = Offset(100f, 75f))
            }) { drawPath(crow, Color.Black) }
        }
    }
}
'''
wr('compose/Theme.kt',imports(s,'androidx.compose.ui.draw.drawBehind'))

# white Ping / Delete on the red WireGuard cards
s=rd(W)
a=s.index('.crowCard()'); z=s.index('Switch(',a)
s=s[:a]+s[a:z].replace('TextButton(','TextButton(colors = androidx.compose.material3.ButtonDefaults.textButtonColors(contentColor = androidx.compose.ui.graphics.Color.White), ')+s[z:]
wr(W,s)
print('red crow cards')

# 28) select a visible group when the selected one is hidden; fetch a newly added subscription at once
s=rd(M)
s=sub(s,'        if (groups.isEmpty()) return@LaunchedEffect\n','''        if (groups.isEmpty()) return@LaunchedEffect
        if (groups.none { it.id == uiState.selectedGroupId }) {
            onAction(MainAction.SelectGroup(groups[0].id))
        }
''')
s=sub(s,'    val latestGroups by rememberUpdatedState(groups)','''    var knownSubs by remember { mutableStateOf<Set<String>?>(null) }
    LaunchedEffect(groups) {
        if (groups.isEmpty()) return@LaunchedEffect
        val now = groups.filter { !MmkvManager.decodeSubscription(it.id)?.url.isNullOrBlank() }.map { it.id }.toSet()
        val before = knownSubs
        knownSubs = now
        if (before != null && (now - before).isNotEmpty()) onAction(MainAction.UpdateSubscriptions)
    }
    val latestGroups by rememberUpdatedState(groups)''')
wr(M,s)
print('hidden group selection fixed')

# 29) launcher name
import glob, os, re
base=sys.argv[1] if len(sys.argv)>1 else '.'
files=glob.glob(os.path.join(base,'**/src/main/res/values*/strings.xml'),recursive=True)
count=0
for f in files:
    t=open(f,encoding='utf-8').read()
    t,n=re.subn(r'(<string name="app_name"[^>]*>)[^<]*(</string>)',r'\g<1>KarasuNet\g<2>',t)
    if n:
        open(f,'w',encoding='utf-8').write(t);count+=n
assert count, 'app_name not found'
print('app name set to KarasuNet')

# 30) KarasuNet logo: in-app picture and launcher icon (images are stored inside this script)
import base64
LOGO = """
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
"""
FG = """
UklGRlw7AABXRUJQVlA4IFA7AACQzACdASqwAbABPj0ejESiIaESOrygIAPEs7dwuqiNjR1eX13mbWV/IfjHjIK58pXnL/sekT1Z
/qj/q+4j+pfT+80X7TfuB7zfp2/vfqDf2v/Sdap6Bnl0/tv8K37mft97Jv/z1h/z3/e/xl8Ef7v/bv2e87fxv5l+zf3L9nf79+2P
yJZW/QP6nzI/j32e/Gf3j/Jf8D/H/vD90v4T/R+EPxz/uvzG+AL8b/kv9//u/7R/2/9xvpc+U/6n9673XZv9B6AvsH9K/zf+N/v/
/b/znpff5fop9lP9T7gH8y/q3+p/uv7q/47/7/Xf++8D78P/wP2e+AD+cf2H/Vf4n8mfpe/lf+h/kP9P+1ntB/Pf7r/0P8f/oP2w
+wT+Vf07/V/3f/O/+X/J////z/dd/4/bn+1X/n9zn9dP+l+eg4mHt3K0MPbuVoYe3crQw9u5Whh7dytDD27laGHt3K0MPbuVoYe3
crQw9u5Whh7dytDD27laGHt3K0MPbuVoYe3crQw9u5Whh7dytDD27laGHuI3Vk8g4TJwoGwCEXW5DGQhJqmyz8vX13KBNQ1QiqGO
VvE68kDUtJ1vp2iMSymrX7rzuCBHRav+4FF3cmAuT5MxpfhFn0NvIhb6aIEZUe55U+5GIdZvgCJjM4UYYjCSQY5/6stTkT5/bdac
10fhug8Zh89QnDNE8u2WiHPfGTWRNl7JiiXcSduzkQue0soflw+qyT6R9G5QsSy8RZrH+DyxPsdIicH4EXLJVOnqJixsp6Gu6M8i
iwfE0dqBiDwEW6QHeweWm+fpjomnO0tvT7LX3+CMVaK+5/LlxbiRGJjuGd/+uskCYmguF/hJ0R0aHCg8nZDOryiYrPnD/9pU7e93
6MqpI0jYtbssu2WaJ5/uCTWD652Xs8yH+HDdGmZUntNbzpc5nHw/6a5XM3Zg0ogFaRn7OYAuX12KLhdjf1X5rxdIb/5jCnjFuzWE
aK46wpDs/2uRAogVJwa84JMtuoOz3Fj9pbmAeAmUpNJ19L0t+glNHbkB3jt6+1IG5w13PoSdQddhyHnG5Jd8bJC8qYccss0GnNHp
w8LP0W6wXx6WpWAucLRrS9kzUG7TSg4Ywf7FkVQlAi3MA8Zi/EsuafmS14Ia8zZj/EJo6czg/61cS+37L7AvqH7Zztp9/W0djze/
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
"""
main=[os.path.dirname(f) for f in glob.glob(os.path.join(base,'**/src/main/AndroidManifest.xml'),recursive=True)
      if '@mipmap/ic_launcher' in open(f,encoding='utf-8').read()]
assert len(main)==1, 'app manifest not found'
main=main[0]
def put(path,data):
    path=os.path.join(main,'res',path)
    os.makedirs(os.path.dirname(path),exist_ok=True)
    open(path,'wb').write(data)
put('drawable-nodpi/karasu_logo.webp',base64.b64decode(LOGO))
put('drawable-nodpi/karasu_fg.webp',base64.b64decode(FG))
put('mipmap-xxxhdpi/karasu_launcher.webp',base64.b64decode(LOGO))
put('mipmap-anydpi-v26/karasu_launcher.xml',b"""<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@android:color/white" />
    <foreground android:drawable="@drawable/karasu_fg" />
</adaptive-icon>
""")
m=os.path.join(main,'AndroidManifest.xml')
t=open(m,encoding='utf-8').read()
t=re.sub(r'@mipmap/ic_launcher(_round)?\b','@mipmap/karasu_launcher',t)
open(m,'w',encoding='utf-8').write(t)
for f in glob.glob(os.path.join(main,'java/**/*.kt'),recursive=True):
    t=open(f,encoding='utf-8').read()
    if 'R.drawable.karasu_icon' in t:
        open(f,'w',encoding='utf-8').write(t.replace('R.drawable.karasu_icon','R.drawable.karasu_logo'))
print('KarasuNet logo added')

# 31) shorter three-dot menu; hide the empty Default group everywhere
root=os.path.join(main,'java/com/v2ray/ang/')
def edit(path,old,new,count=1):
    t=open(root+path,encoding='utf-8').read()
    assert t.count(old)==count, f'{path}: {old!r} found {t.count(old)} times'
    open(root+path,'w',encoding='utf-8').write(t.replace(old,new))
edit('ui/mobile/main/component/MainImportMenu.kt','items = MainMoreMenuAction.entries,','''items = MainMoreMenuAction.entries.filter {
        it !in setOf(
            MainMoreMenuAction.RestartService, MainMoreMenuAction.DeleteAll, MainMoreMenuAction.DeleteDuplicate,
            MainMoreMenuAction.DeleteInvalid, MainMoreMenuAction.ExportAll, MainMoreMenuAction.UpdateSubscriptionsMore
        )
    },''')
# Default stays in storage (manual configs live there) and shows only when it holds a config.
shown='.filter { it.guid != com.v2ray.ang.AppConfig.DEFAULT_SUBSCRIPTION_ID || MmkvManager.decodeServerList(it.guid).isNotEmpty() }'
edit('vm/MainViewModel.kt','result += MmkvManager.decodeSubscriptions()\n','result += MmkvManager.decodeSubscriptions()'+shown+'\n')
V='vm/SubscriptionsViewModel.kt'
t=open(root+V,encoding='utf-8').read()
assert t.count('subscriptions.toList()')>=3
t=t.replace('MutableStateFlow(subscriptions.toList())','MutableStateFlow(subscriptions'+shown+')')
t=t.replace('_subsFlow.value = subscriptions.toList()','_subsFlow.value = subscriptions'+shown)
open(root+V,'w',encoding='utf-8').write(t)
print('menu shortened, empty Default group hidden')

# 32) Default is never updated; it only holds single configs and shows up when one is added
DEF='com.v2ray.ang.AppConfig.DEFAULT_SUBSCRIPTION_ID'
edit('handler/AngConfigManager.kt','subscriptions.fold(SubscriptionUpdateResult()) { acc, subscription ->',
     f'subscriptions.filter {{ it.guid != {DEF} }}.fold(SubscriptionUpdateResult()) {{ acc, subscription ->')
edit('ui/mobile/main/component/MainScreen.kt','val groups = allGroups.filter { !MmkvManager.decodeSubscription(it.id)?.url.isNullOrBlank() }\n',
     f'val groups = allGroups.filter {{ it.id == {DEF} || !MmkvManager.decodeSubscription(it.id)?.url.isNullOrBlank() }}\n')
# Single configs (clipboard, QR, file) go to Default, so a subscription update cannot wipe them.
edit('vm/MainViewModel.kt','configText, uiState.value.selectedGroupId, true',f'configText, {DEF}, true')
edit('vm/MainViewModel.kt','        result += MmkvManager.decodeSubscriptions()',
     f'''        if (MmkvManager.decodeSubscription({DEF}) == null && MmkvManager.decodeServerList({DEF}).isNotEmpty()) {{
            MmkvManager.encodeSubscription({DEF}, SubscriptionItem().apply {{ remarks = "Default" }})
        }}
        result += MmkvManager.decodeSubscriptions()''')
# Manually typed configs as well (only the "add" screen, the first match; editing keeps its group).
A=root+'ui/mobile/main/MainActivity.kt'
t=open(A,encoding='utf-8').read()
old='putExtra("subscriptionId", mainViewModel.uiState.value.selectedGroupId)'
assert t.count(old)==2
open(A,'w',encoding='utf-8').write(t.replace(old,f'putExtra("subscriptionId", {DEF})',1))
print('Default excluded from updates; single configs go there')

# 33) when the last Default config is gone (deleted from any screen), rebuild the tabs without Default
edit('vm/MainViewModel.kt','private fun updateGroupUi(groupId: String, servers: List<ServersCache>) {\n',
     f'''private fun updateGroupUi(groupId: String, servers: List<ServersCache>) {{
        if (groupId == {DEF} && MmkvManager.decodeServerList(groupId).isEmpty() &&
            uiState.value.groups.any {{ it.id == groupId }}
        ) {{
            setupGroupTab(forceRefresh = true)
        }}
''')
print('empty Default tab removed after delete')
