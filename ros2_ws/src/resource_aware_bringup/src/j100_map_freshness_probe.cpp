// SPDX-License-Identifier: BSD-3-Clause
// Passive, one-shot P1-A probe for retained and live /map delivery.

#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <memory>
#include <string>
#include <thread>
#include "nav_msgs/msg/occupancy_grid.hpp"
#include "rclcpp/rclcpp.hpp"
#include "rosgraph_msgs/msg/clock.hpp"

namespace
{

using SteadyClock = std::chrono::steady_clock;

constexpr char kMapTopic[] = "/map";
constexpr char kClockTopic[] = "/clock";
constexpr char kExpectedMapFrame[] = "map";
constexpr char kExpectedPublisher[] = "slam_toolbox";
constexpr double kStartupTimeoutSec = 20.0;
constexpr double kRefreshTimeoutSec = 12.0;
constexpr double kMaxMapAgeSec = 12.0;
constexpr double kMaxFutureSkewSec = 0.25;
constexpr double kClockStaleTimeoutSec = 2.0;

enum ExitCode : int
{
  kPass = 0,
  kNoInitialMap = 2,
  kNoFreshMap = 3,
  kMapNotCurrent = 4,
  kInvalidMap = 5,
  kClockFailure = 6,
  kPublisherTopologyFailure = 7,
  kInvalidConfiguration = 64,
};

double elapsed_seconds(
  const SteadyClock::time_point & start,
  const SteadyClock::time_point & end)
{
  return std::chrono::duration<double>(end - start).count();
}

std::int64_t stamp_nanoseconds(const builtin_interfaces::msg::Time & stamp)
{
  return static_cast<std::int64_t>(stamp.sec) * 1000000000LL +
         static_cast<std::int64_t>(stamp.nanosec);
}

class MapFreshnessProbe final : public rclcpp::Node
{
public:
  explicit MapFreshnessProbe(const rclcpp::NodeOptions & options)
  : Node("j100_map_freshness_probe", options),
    start_wall_(SteadyClock::now())
  {
    auto map_qos = rclcpp::QoS(rclcpp::KeepLast(1));
    map_qos.reliable().transient_local();
    map_subscription_ = create_subscription<nav_msgs::msg::OccupancyGrid>(
      kMapTopic,
      map_qos,
      [this](const nav_msgs::msg::OccupancyGrid::SharedPtr message) {
        map_callback(*message);
      });

    auto clock_qos = rclcpp::QoS(rclcpp::KeepLast(1));
    clock_qos.best_effort().durability_volatile();
    clock_subscription_ = create_subscription<rosgraph_msgs::msg::Clock>(
      kClockTopic,
      clock_qos,
      [this](const rosgraph_msgs::msg::Clock::SharedPtr message) {
        clock_callback(*message);
      });
  }

  void evaluate()
  {
    if (finished_) {
      return;
    }

    const auto now = SteadyClock::now();
    if (!baseline_seen_) {
      if (elapsed_seconds(start_wall_, now) >= kStartupTimeoutSec) {
        finish(kNoInitialMap, "no valid retained/current map received");
      }
      return;
    }

    const double baseline_elapsed = elapsed_seconds(baseline_wall_, now);
    if (refresh_seen_ && clock_is_current(now) && publisher_is_expected()) {
      const double map_age_sec = static_cast<double>(
        latest_clock_stamp_ns_ - latest_map_stamp_ns_) / 1.0e9;
      if (
        map_age_sec >= -kMaxFutureSkewSec &&
        map_age_sec <= kMaxMapAgeSec)
      {
        finish(kPass, "retained map plus strictly newer current map received");
        return;
      }
    }

    if (baseline_elapsed < kRefreshTimeoutSec) {
      return;
    }

    if (!refresh_seen_) {
      finish(kNoFreshMap, "no strictly newer map within 12 wall seconds");
    } else if (!clock_has_advanced_ || !clock_is_current(now) || clock_rewound_) {
      finish(kClockFailure, "simulation clock absent, stale, or non-monotonic");
    } else if (!publisher_is_expected()) {
      finish(
        kPublisherTopologyFailure,
        "expected exactly one /map publisher named slam_toolbox");
    } else {
      finish(kMapNotCurrent, "newest map is stale or future-dated versus /clock");
    }
  }

  bool finished() const
  {
    return finished_;
  }

  int exit_code() const
  {
    return exit_code_;
  }

private:
  bool valid_map(const nav_msgs::msg::OccupancyGrid & message) const
  {
    const auto width = static_cast<std::uint64_t>(message.info.width);
    const auto height = static_cast<std::uint64_t>(message.info.height);
    if (
      message.header.frame_id != kExpectedMapFrame ||
      stamp_nanoseconds(message.header.stamp) <= 0 ||
      width == 0 || height == 0 ||
      !std::isfinite(message.info.resolution) ||
      message.info.resolution <= 0.0F)
    {
      return false;
    }
    if (height > std::numeric_limits<std::uint64_t>::max() / width) {
      return false;
    }
    return message.data.size() == width * height;
  }

  void map_callback(const nav_msgs::msg::OccupancyGrid & message)
  {
    if (finished_) {
      return;
    }
    ++map_sample_count_;
    if (!valid_map(message)) {
      finish(kInvalidMap, "invalid OccupancyGrid structure, frame, or stamp");
      return;
    }

    const auto now = SteadyClock::now();
    const std::int64_t map_stamp_ns = stamp_nanoseconds(message.header.stamp);
    if (!baseline_seen_) {
      baseline_seen_ = true;
      baseline_wall_ = now;
      baseline_map_stamp_ns_ = map_stamp_ns;
      latest_map_stamp_ns_ = map_stamp_ns;
      return;
    }

    if (map_stamp_ns > latest_map_stamp_ns_) {
      latest_map_stamp_ns_ = map_stamp_ns;
      latest_map_wall_ = now;
      ++newer_map_sample_count_;
      if (
        elapsed_seconds(baseline_wall_, now) <= kRefreshTimeoutSec)
      {
        refresh_seen_ = true;
      }
    }
  }

  void clock_callback(const rosgraph_msgs::msg::Clock & message)
  {
    if (finished_) {
      return;
    }
    const auto now = SteadyClock::now();
    const std::int64_t clock_stamp_ns = stamp_nanoseconds(message.clock);
    if (clock_seen_) {
      if (clock_stamp_ns > latest_clock_stamp_ns_) {
        clock_has_advanced_ = true;
      } else if (clock_stamp_ns < latest_clock_stamp_ns_) {
        clock_rewound_ = true;
      }
    }
    clock_seen_ = true;
    latest_clock_stamp_ns_ = clock_stamp_ns;
    latest_clock_wall_ = now;
  }

  bool clock_is_current(const SteadyClock::time_point & now) const
  {
    return clock_seen_ && clock_has_advanced_ && !clock_rewound_ &&
           elapsed_seconds(latest_clock_wall_, now) <= kClockStaleTimeoutSec;
  }

  bool publisher_is_expected()
  {
    const auto publishers = get_publishers_info_by_topic(kMapTopic);
    if (publishers.size() != 1U) {
      publisher_count_ = publishers.size();
      publisher_name_.clear();
      return false;
    }
    publisher_count_ = 1U;
    publisher_name_ = publishers.front().node_name();
    return publisher_name_ == kExpectedPublisher;
  }

  void finish(const int code, const std::string & reason)
  {
    if (finished_) {
      return;
    }
    finished_ = true;
    exit_code_ = code;
    const char * status = code == kPass ? "PASS" : "FAIL";
    const double refresh_gap_sec =
      refresh_seen_ ? elapsed_seconds(baseline_wall_, latest_map_wall_) : -1.0;
    const double map_age_sec =
      clock_seen_ && baseline_seen_ ?
      static_cast<double>(latest_clock_stamp_ns_ - latest_map_stamp_ns_) /
      1.0e9 : -1.0;
    std::cout << "MAP_FRESHNESS: " << status
              << " reason=\"" << reason << "\""
              << " samples=" << map_sample_count_
              << " newer_samples=" << newer_map_sample_count_
              << " baseline_stamp_ns=" << baseline_map_stamp_ns_
              << " latest_stamp_ns=" << latest_map_stamp_ns_
              << " refresh_gap_sec=" << refresh_gap_sec
              << " map_age_sec=" << map_age_sec
              << " publishers=" << publisher_count_
              << " publisher=\"" << publisher_name_ << "\""
              << std::endl;
  }

  rclcpp::Subscription<nav_msgs::msg::OccupancyGrid>::SharedPtr map_subscription_;
  rclcpp::Subscription<rosgraph_msgs::msg::Clock>::SharedPtr clock_subscription_;

  SteadyClock::time_point start_wall_;
  SteadyClock::time_point baseline_wall_;
  SteadyClock::time_point latest_map_wall_;
  SteadyClock::time_point latest_clock_wall_;
  bool baseline_seen_{false};
  bool refresh_seen_{false};
  bool clock_seen_{false};
  bool clock_has_advanced_{false};
  bool clock_rewound_{false};
  bool finished_{false};
  int exit_code_{kInvalidConfiguration};
  std::size_t map_sample_count_{0U};
  std::size_t newer_map_sample_count_{0U};
  std::size_t publisher_count_{0U};
  std::int64_t baseline_map_stamp_ns_{0};
  std::int64_t latest_map_stamp_ns_{0};
  std::int64_t latest_clock_stamp_ns_{0};
  std::string publisher_name_;
};

}  // namespace

int main(int argc, char ** argv)
{
  const char * localhost_only = std::getenv("ROS_LOCALHOST_ONLY");
  if (localhost_only == nullptr || std::string(localhost_only) != "1") {
    std::cerr << "MAP_FRESHNESS: FAIL reason=\"ROS_LOCALHOST_ONLY must be 1\""
              << std::endl;
    return kInvalidConfiguration;
  }

  rclcpp::init(argc, argv);
  rclcpp::NodeOptions options;
  options.enable_rosout(false);
  options.start_parameter_services(false);
  options.start_parameter_event_publisher(false);

  auto node = std::make_shared<MapFreshnessProbe>(options);
  rclcpp::executors::SingleThreadedExecutor executor;
  executor.add_node(node);
  while (rclcpp::ok() && !node->finished()) {
    executor.spin_some();
    node->evaluate();
    std::this_thread::sleep_for(std::chrono::milliseconds(20));
  }

  const int exit_code = node->finished() ? node->exit_code() : 130;
  executor.remove_node(node);
  node.reset();
  rclcpp::shutdown();
  return exit_code;
}
