using UnityEngine;
using System.Collections;

public class Timer
{
    private static MonoBehaviour behaviour;
    public delegate void Task();

    public static void Schedule(MonoBehaviour _behaviour, float delay, Task task) //Sau "delay" giây thì thực hiện "task" này ở đối tượng "_behaviour" này
    {
        if (_behaviour == null)
        {
            Debug.LogWarning("[Timer] Schedule 的宿主 MonoBehaviour 为 null，任务已跳过");
            return;
        }

        // 宿主对象未激活时 StartCoroutine 会直接失败并抛
        // "Coroutine couldn't be started because the game object 'xxx' is inactive!"。
        // 典型场景：UI_Game.OpenUI 先调 Setup() 再调 Open()（Open 里才 SetActive(true)），
        // Setup 里的 Timer.Schedule 就会打在这个还没激活的对象上。
        // 这里改用常驻计时器兜底，保证延迟任务仍然按原时间触发。
        if (!_behaviour.isActiveAndEnabled)
        {
            Runner.Schedule(delay, task);
            return;
        }

        behaviour = _behaviour;
        behaviour.StartCoroutine(DoTask(task, delay));
    }

    private static IEnumerator DoTask(Task task, float delay)
    {
        yield return Cache.GetWFS(delay);
        //if(SceneManager.ins.async == null)
        if (task != null) task();
    }

    /// <summary>
    /// 宿主未激活时的兜底计时器：常驻对象，随场景切换不销毁。
    /// </summary>
    private class Runner : MonoBehaviour
    {
        private static Runner instance;

        public static void Schedule(float delay, Task task)
        {
            if (instance == null)
            {
                var go = new GameObject("[TimerRunner]");
                go.hideFlags = HideFlags.HideInHierarchy;
                Object.DontDestroyOnLoad(go);
                instance = go.AddComponent<Runner>();
            }

            instance.StartCoroutine(Run(delay, task));
        }

        private static IEnumerator Run(float delay, Task task)
        {
            yield return Cache.GetWFS(delay);
            if (task != null) task();
        }
    }
}
